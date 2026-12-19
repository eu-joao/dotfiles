#!/usr/bin/env python3
"""Verifica o sistema de temas de ponta a ponta.

Roda o set-theme de verdade num HOME temporario, sem tocar na
configuracao ativa: confere a estrutura das paletas e dos arquivos
gerados, casos de paleta quebrada, e a carga dos fragmentos gerados
pelo tmux, pelo xrdb (somente leitura) e pelo nvim em modo headless.

Uso: python3 tests/check_themes.py
"""

import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "dot_local/bin/executable_set-theme"
PALETTES_SRC = ROOT / "dot_config/themes"
XRESOURCES_SRC = ROOT / "dot_config/xterm/Xresources"
THEME_IDS = ["catppuccin-mocha", "dracula", "gruvbox", "rose-pine"]

sandboxes = []
failures = []


class Sandbox:
    """Um HOME temporario com as paletas do repo e um xrdb falso.

    O xrdb falso (exit 0) impede que o reload do set-theme altere o
    display real; o teste do xrdb de verdade usa -n, so leitura.
    """

    def __init__(self):
        self.home = pathlib.Path(tempfile.mkdtemp(prefix="set-theme-test-"))
        sandboxes.append(self.home)
        (self.home / ".config/themes").mkdir(parents=True)
        for palette in PALETTES_SRC.glob("*/palette.toml"):
            dest = self.home / ".config/themes" / palette.parent.name
            dest.mkdir()
            shutil.copyfile(palette, dest / "palette.toml")
        fakebin = self.home / "fakebin"
        fakebin.mkdir()
        shim = fakebin / "xrdb"
        shim.write_text("#!/bin/sh\nexit 0\n")
        shim.chmod(0o755)
        (self.home / "tmux-tmp").mkdir()
        xterm_dir = self.home / ".config/xterm"
        xterm_dir.mkdir(parents=True)
        shutil.copyfile(XRESOURCES_SRC, xterm_dir / "Xresources")
        (self.home / ".Xresources").write_text(
            '#include ".config/xterm/Xresources"\n')

    def env(self, path=None):
        env = dict(os.environ)
        env["HOME"] = str(self.home)
        env["TMUX_TMPDIR"] = str(self.home / "tmux-tmp")
        env["PATH"] = path or f"{self.home / 'fakebin'}:{os.environ['PATH']}"
        return env

    def run_set_theme(self, *args, path=None, input_text=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True, text=True, timeout=60,
            env=self.env(path=path), input=input_text)

    def palette(self, theme_id):
        path = self.home / ".config/themes" / theme_id / "palette.toml"
        return tomllib.loads(path.read_text())

    def generated(self):
        files = {
            "xterm": self.home / ".config/xterm/themes/current",
            "tmux": self.home / ".config/tmux/themes/current.conf",
            "nvim": self.home / ".config/nvim/lua/config/current_theme.lua",
            "state": self.home / ".local/state/set-theme/current",
        }
        return {name: path.read_bytes() for name, path in files.items()}


def check(cond, message):
    if not cond:
        raise AssertionError(message)


def run_test(name, fn):
    try:
        fn()
    except Exception as exc:  # noqa: BLE001 - relatar e seguir para o proximo
        failures.append((name, exc))
        print(f"FALHOU {name}: {exc}")
    else:
        print(f"ok {name}")


def test_apply_theme(theme_id):
    def run():
        sb = Sandbox()
        palette = sb.palette(theme_id)
        result = sb.run_set_theme(theme_id)
        check(result.returncode == 0,
              f"rc={result.returncode} stderr={result.stderr.strip()}")
        generated = sb.generated()
        check(generated["state"].decode().strip() == theme_id, "estado errado")

        xterm = generated["xterm"].decode()
        cores = palette["cores"]
        for key, resource in [
            ("fg", "foreground"), ("bg", "background"), ("cursor", "cursorColor"),
            ("pointer", "pointerColor"), ("selection_bg", "highlightColor"),
            ("selection_fg", "highlightTextColor"), ("bold", "colorBD"),
            ("underline", "colorUL"), ("italic", "colorIT"), ("blink", "colorBL"),
        ]:
            line = f"UXTerm*{resource}: {cores[key]}"
            check(line in xterm, f"xterm sem a linha {line!r}")
        for i, hexvalue in enumerate(cores["ansi"]):
            line = f"UXTerm*color{i}: {hexvalue}"
            check(line in xterm, f"xterm sem a linha {line!r}")

        tmux_text = generated["tmux"].decode()
        tmux_pal = palette["tmux"]
        for line in [
            f'set -g @theme-bg "{cores["bg"]}"',
            f'set -g @theme-fg "{cores["fg"]}"',
            f'set -g @theme-accent "{tmux_pal["accent"]}"',
            f'set -g @status-current-fg "{tmux_pal["accent"]}"',
            f'set -g @window-inactive-fg "{tmux_pal["inactive_fg"]}"',
            'set -g mode-style "fg=#{@theme-bg},bg=#{@theme-accent}"',
        ]:
            check(line in tmux_text, f"tmux sem a linha {line!r}")
    return run


def mutate_palette(sb, theme_id, mutate):
    path = sb.home / ".config/themes" / theme_id / "palette.toml"
    text = path.read_text()
    path.write_text(mutate(text))


def test_broken_palette(name, mutate):
    def run():
        sb = Sandbox()
        result = sb.run_set_theme("rose-pine")
        check(result.returncode == 0, "baseline falhou")
        before = sb.generated()
        mutate_palette(sb, "rose-pine", mutate)
        result = sb.run_set_theme("rose-pine")
        check(result.returncode != 0,
              f"paleta quebrada aceita, rc=0, stdout={result.stdout.strip()}")
        check(sb.generated() == before,
              "arquivos do tema ativo mudaram com paleta quebrada")
    run_test(name, run)


def test_tmux_dynamic():
    sb = Sandbox()
    palette = sb.palette("dracula")
    result = sb.run_set_theme("dracula")
    check(result.returncode == 0, result.stderr)
    tmux = shutil.which("tmux")
    check(tmux is not None, "tmux nao encontrado para o teste dinamico")
    socket = f"checkthemes{os.getpid()}"
    minimal = sb.home / "tmux-test.conf"
    minimal.write_text("# config minima do teste\n")
    env = sb.env()
    try:
        started = subprocess.run(
            [tmux, "-L", socket, "-f", str(minimal), "new-session", "-d", "-s", "check"],
            capture_output=True, text=True, timeout=30, env=env)
        check(started.returncode == 0, f"tmux nao subiu: {started.stderr.strip()}")
        current = sb.home / ".config/tmux/themes/current.conf"
        sourced = subprocess.run(
            [tmux, "-L", socket, "source-file", str(current)],
            capture_output=True, text=True, timeout=30, env=env)
        check(sourced.returncode == 0, f"source falhou: {sourced.stderr.strip()}")
        shown = subprocess.run(
            [tmux, "-L", socket, "show", "-g", "@theme-bg"],
            capture_output=True, text=True, timeout=30, env=env)
        expected = f'@theme-bg "{palette["cores"]["bg"]}"'
        check(expected in shown.stdout,
              f"esperado {expected!r} em {shown.stdout.strip()!r}")
    finally:
        subprocess.run([tmux, "-L", socket, "kill-server"],
                       capture_output=True, timeout=30, env=env)


def test_xrdb_dynamic():
    sb = Sandbox()
    palette = sb.palette("gruvbox")
    result = sb.run_set_theme("gruvbox")
    check(result.returncode == 0, result.stderr)
    xrdb = shutil.which("xrdb")
    check(xrdb is not None, "xrdb nao encontrado para o teste dinamico")
    shown = subprocess.run(
        [xrdb, "-n", "-merge", str(sb.home / ".Xresources")],
        capture_output=True, text=True, timeout=30)
    check(shown.returncode == 0, f"xrdb -n falhou: {shown.stderr.strip()}")
    check(palette["cores"]["ansi"][13] in shown.stdout,
          "cor 13 do tema nao aparece na saida do xrdb -n")
    check("UXTerm*foreground:" in shown.stdout, "foreground ausente no xrdb -n")


def test_nvim_dynamic():
    sb = Sandbox()
    for theme_id in THEME_IDS:
        result = sb.run_set_theme(theme_id)
        check(result.returncode == 0, result.stderr)
        palette = sb.palette(theme_id)
        fragment = sb.home / ".config/nvim/lua/config/current_theme.lua"
        shown = subprocess.run(
            ["nvim", "--headless", "-u", "NONE",
             "-c", f"lua io.write(tostring(dofile({str(fragment)!r})))", "+qa"],
            capture_output=True, text=True, timeout=30, env=sb.env())
        check(shown.stdout.strip() == palette["nvim"]["colorscheme"],
              f"{theme_id}: fragmento devolveu {shown.stdout.strip()!r}")


def test_numbered_menu():
    sb = Sandbox()
    path = f"{sb.home / 'fakebin'}:/usr/bin:/bin"
    check(shutil.which("fzf", path=path) is None,
          "o cenario do menu numerado exige um PATH sem fzf")
    result = sb.run_set_theme(path=path, input_text="2\n")
    check(result.returncode == 0,
          f"rc={result.returncode} stderr={result.stderr.strip()}")
    state = (sb.home / ".local/state/set-theme/current").read_text().strip()
    check(state == "dracula", f"menu numerado escolheu {state!r}, esperado 'dracula'")


def main():
    for theme_id in THEME_IDS:
        run_test(f"aplicar tema {theme_id}", test_apply_theme(theme_id))

    test_broken_palette("paleta sem token obrigatorio", lambda text:
                        text.replace('bg           = "#191724"\n', ""))
    test_broken_palette("paleta com chave desconhecida", lambda text:
                        text.replace("[cores]\n", '[cores]\ninventada = "#000000"\n', 1))
    test_broken_palette("paleta com hex invalido", lambda text:
                        text.replace('"#191724"', '"vermelho"', 1))

    run_test("tmux carrega o current.conf", test_tmux_dynamic)
    run_test("xrdb le o Xresources com o current", test_xrdb_dynamic)
    run_test("nvim le o current_theme.lua", test_nvim_dynamic)
    run_test("menu numerado sem fzf", test_numbered_menu)

    for path in sandboxes:
        shutil.rmtree(path, ignore_errors=True)

    if failures:
        print(f"\n{len(failures)} teste(s) falharam")
        return 1
    print("\ntodos os testes passaram")
    return 0


if __name__ == "__main__":
    sys.exit(main())
