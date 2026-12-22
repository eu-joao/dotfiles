#!/usr/bin/env python3
"""Verifica o sistema de temas de ponta a ponta.

Roda o set-theme de verdade num HOME temporario, sem tocar na
configuracao ativa: confere a estrutura das paletas e dos arquivos
gerados, casos de paleta quebrada, a carga dos fragmentos gerados
pelo tmux (com a configuracao real), pelo xrdb (somente leitura) e
pelo nvim em modo headless (fragmento e themes.lua).

Uso: python3 tests/check_themes.py
"""

import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "dot_local/bin/executable_set-theme"
RUN_ONCE = ROOT / ".chezmoiscripts/run_once_after_tema-padrao.sh"
PALETTES_SRC = ROOT / "dot_config/themes"
XRESOURCES_SRC = ROOT / "dot_config/xterm/Xresources"
TMUX_CONF_SRC = ROOT / "dot_config/tmux/tmux.conf"
NVIM_THEMES_SRC = ROOT / "dot_config/nvim/lua/plugins/themes.lua"
NVIM_COLORS_SRC = ROOT / "dot_config/nvim/colors"
FISH_CONF_SRC = ROOT / "dot_config/fish/config.fish"
THEME_IDS = sorted(p.parent.name for p in PALETTES_SRC.glob("*/palette.toml"))
KNOWN_THEME_IDS = {"catppuccin-mocha", "dracula", "gruvbox", "nier-automata", "rose-pine", "solarized-osaka", "tokyonight"}


class ThemeTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="set-theme-test-")
        self.addCleanup(self._tmp.cleanup)
        self.home = pathlib.Path(self._tmp.name)

        (self.home / ".config/themes").mkdir(parents=True)
        for palette in PALETTES_SRC.glob("*/palette.toml"):
            dest = self.home / ".config/themes" / palette.parent.name
            dest.mkdir()
            shutil.copyfile(palette, dest / "palette.toml")

        # xrdb falso: impede que o reload do set-theme altere o display
        # real. O teste do xrdb de verdade usa -n, somente leitura.
        self.fakebin = self.home / "fakebin"
        self.fakebin.mkdir()
        shim = self.fakebin / "xrdb"
        shim.write_text("#!/bin/sh\nexit 0\n")
        shim.chmod(0o755)
        self.emptybin = self.home / "emptybin"
        self.emptybin.mkdir()
        (self.home / "tmux-tmp").mkdir()

        local_bin = self.home / ".local/bin"
        local_bin.mkdir(parents=True)
        deployed = local_bin / "set-theme"
        shutil.copyfile(SCRIPT, deployed)
        deployed.chmod(0o755)

        xterm_dir = self.home / ".config/xterm"
        xterm_dir.mkdir(parents=True)
        shutil.copyfile(XRESOURCES_SRC, xterm_dir / "Xresources")
        (self.home / ".Xresources").write_text(
            '#include ".config/xterm/Xresources"\n')

        # Copia da configuracao real do tmux, com dois ajustes so do
        # sandbox: o servidor nao encerra sem sessoes e a shell e a do
        # sistema (a config real aponta para o fish do Homebrew).
        tmux_dir = self.home / ".config/tmux"
        tmux_dir.mkdir(parents=True)
        tmux_conf = TMUX_CONF_SRC.read_text()
        tmux_conf += (
            "\n# ajustes apenas do sandbox de teste\n"
            "set -g exit-empty off\n"
            "set -g default-shell \"/bin/sh\"\n"
        )
        (tmux_dir / "tmux.conf").write_text(tmux_conf)

        nvim_plugins = self.home / ".config/nvim/lua/plugins"
        nvim_plugins.mkdir(parents=True)
        shutil.copyfile(NVIM_THEMES_SRC, nvim_plugins / "themes.lua")

        # Colorschemes locais (ex.: nier-automata): copia o diretorio
        # colors/ inteiro, para o teste provar que eles carregam.
        if NVIM_COLORS_SRC.is_dir():
            shutil.copytree(
                NVIM_COLORS_SRC, self.home / ".config/nvim/colors")

        fish_dir = self.home / ".config/fish"
        fish_dir.mkdir(parents=True)
        shutil.copyfile(FISH_CONF_SRC, fish_dir / "config.fish")

    def env(self, path=None):
        env = dict(os.environ)
        env["HOME"] = str(self.home)
        env["XDG_CONFIG_HOME"] = str(self.home / ".config")
        env["TERM"] = "xterm-256color"
        env["TMUX_TMPDIR"] = str(self.home / "tmux-tmp")
        env["PATH"] = path or f"{self.fakebin}:{os.environ.get('PATH', '')}"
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
            "fish": self.home / ".config/fish/themes/current.fish",
            "state": self.home / ".local/state/set-theme/current",
        }
        return {name: path.read_bytes() for name, path in files.items()}

    def apply_ok(self, theme_id):
        result = self.run_set_theme(theme_id)
        self.assertEqual(result.returncode, 0,
                         f"rc={result.returncode} stderr={result.stderr.strip()}")
        return result

    def mutate_rose_pine(self, mutate):
        path = self.home / ".config/themes/rose-pine/palette.toml"
        path.write_text(mutate(path.read_text()))

    def assert_broken_palette_keeps_current(self, mutate):
        self.apply_ok("rose-pine")
        before = self.generated()
        self.mutate_rose_pine(mutate)
        result = self.run_set_theme("rose-pine")
        self.assertNotEqual(result.returncode, 0,
                            f"stdout={result.stdout.strip()}")
        self.assertEqual(self.generated(), before)


class TestTemas(ThemeTestCase):
    def test_temas_esperados_existem(self):
        self.assertTrue(KNOWN_THEME_IDS <= set(THEME_IDS),
                        f"esperados {sorted(KNOWN_THEME_IDS)} em {THEME_IDS}")

    def test_aplica_cada_tema_detectado(self):
        for theme_id in THEME_IDS:
            with self.subTest(theme=theme_id):
                palette = self.palette(theme_id)
                self.apply_ok(theme_id)
                generated = self.generated()
                self.assertEqual(
                    generated["state"].decode().strip(), theme_id)

                xterm = generated["xterm"].decode()
                cores = palette["cores"]
                for key, resource in [
                    ("fg", "foreground"), ("bg", "background"),
                    ("cursor", "cursorColor"), ("pointer", "pointerColor"),
                    ("selection_bg", "highlightColor"),
                    ("selection_fg", "highlightTextColor"),
                    ("bold", "colorBD"), ("underline", "colorUL"),
                    ("italic", "colorIT"), ("blink", "colorBL"),
                ]:
                    self.assertIn(f"UXTerm*{resource}: {cores[key]}", xterm)
                for i, hexvalue in enumerate(cores["ansi"]):
                    self.assertIn(f"UXTerm*color{i}: {hexvalue}", xterm)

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
                    self.assertIn(line, tmux_text)

                fish_text = generated["fish"].decode()
                for line in [
                    f'set -g fish_color_command "{tmux_pal["accent"]}"',
                    f'set -g fish_color_quote "{cores["ansi"][3]}"',
                    f'set -g fish_color_comment "{tmux_pal["inactive_fg"]}"',
                    f'set -g fish_color_error "{cores["ansi"][1]}"',
                    f'set -g fish_color_selection "{cores["selection_bg"]}"',
                ]:
                    self.assertIn(line, fish_text)

    def test_idempotente(self):
        self.apply_ok("dracula")
        before = self.generated()
        self.apply_ok("dracula")
        self.assertEqual(self.generated(), before)

    def test_desconhecido_nao_altera_nada(self):
        self.apply_ok("dracula")
        before = self.generated()
        result = self.run_set_theme("solarized")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.generated(), before)

    def test_list_e_current(self):
        result = self.run_set_theme("--current")
        self.assertNotEqual(result.returncode, 0)
        result = self.run_set_theme("--list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.split(), THEME_IDS)
        self.apply_ok("dracula")
        result = self.run_set_theme("--current")
        self.assertEqual(result.stdout.strip(), "dracula")

    def test_list_com_paleta_quebrada_falha(self):
        self.mutate_rose_pine(
            lambda text: re.sub(r'(?m)^bg\s*=.*$', 'bg = "vermelho"', text, count=1))
        result = self.run_set_theme("--list")
        self.assertNotEqual(result.returncode, 0)

    def test_tema_com_flag_eh_erro_de_uso(self):
        result = self.run_set_theme("dracula", "--list")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(
            (self.home / ".local/state/set-theme/current").exists())


class TestPaletaQuebrada(ThemeTestCase):
    def test_sem_token_obrigatorio(self):
        self.assert_broken_palette_keeps_current(
            lambda text: re.sub(r'(?m)^bg\s*=.*\n', '', text, count=1))

    def test_com_chave_desconhecida(self):
        self.assert_broken_palette_keeps_current(
            lambda text: text.replace(
                "[cores]\n", '[cores]\ninventada = "#000000"\n', 1))

    def test_com_hex_invalido(self):
        self.assert_broken_palette_keeps_current(
            lambda text: re.sub(
                r'(?m)^bg\s*=.*$', 'bg = "vermelho"', text, count=1))


class TestDinamico(ThemeTestCase):
    def tmux(self, socket, *args):
        binary = shutil.which("tmux")
        self.assertIsNotNone(binary, "tmux nao encontrado para o teste dinamico")
        return subprocess.run(
            [binary, "-L", socket, *args],
            capture_output=True, text=True, timeout=30, env=self.env())

    def start_tmux_server(self, socket):
        conf = self.home / ".config/tmux/tmux.conf"
        self.addCleanup(lambda: self.tmux(socket, "kill-server"))
        started = self.tmux(
            socket, "-f", str(conf), "new-session", "-d", "-s", "check")
        self.assertEqual(started.returncode, 0,
                         f"tmux nao subiu: {started.stderr.strip()}")

    def test_tmux_conf_real_carrega_current(self):
        self.apply_ok("dracula")
        socket = f"checkthemes{os.getpid()}a"
        self.start_tmux_server(socket)
        shown = self.tmux(socket, "show", "-g", "@theme-bg")
        self.assertIn('@theme-bg "#282a36"', shown.stdout)

    def test_tmux_conf_sem_current_sobe_sem_tema(self):
        self.apply_ok("dracula")
        (self.home / ".config/tmux/themes/current.conf").unlink()
        socket = f"checkthemes{os.getpid()}b"
        self.start_tmux_server(socket)
        shown = self.tmux(socket, "show", "-g", "@theme-bg")
        self.assertNotEqual(shown.returncode, 0)

    def test_xrdb_le_xresources_com_current(self):
        palette = self.palette("gruvbox")
        self.apply_ok("gruvbox")
        xrdb = shutil.which("xrdb")
        self.assertIsNotNone(xrdb, "xrdb nao encontrado para o teste dinamico")
        shown = subprocess.run(
            [xrdb, "-n", "-merge", str(self.home / ".Xresources")],
            capture_output=True, text=True, timeout=30)
        self.assertEqual(shown.returncode, 0, shown.stderr.strip())
        self.assertIn(palette["cores"]["ansi"][13], shown.stdout)
        self.assertIn("UXTerm*foreground:", shown.stdout)

    def nvim_probe(self, code):
        probe = self.home / "probe.lua"
        probe.write_text(code)
        result = subprocess.run(
            ["nvim", "--headless", "-u", "NONE", "-c", f"luafile {probe}", "+qa"],
            capture_output=True, text=True, timeout=30, env=self.env())
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def test_nvim_fragmento_e_themes_lua(self):
        fragment_probe = (
            "io.write(tostring(dofile("
            "vim.fn.expand('~/.config/nvim/lua/config/current_theme.lua'))))"
        )
        themes_probe = (
            "local specs = dofile(vim.fn.expand("
            "'~/.config/nvim/lua/plugins/themes.lua'))\n"
            "for _, spec in ipairs(specs) do\n"
            "  if spec[1] == 'LazyVim/LazyVim' then\n"
            "    io.write(spec.opts.colorscheme)\n"
            "  end\n"
            "end"
        )
        for theme_id in THEME_IDS:
            with self.subTest(theme=theme_id):
                self.apply_ok(theme_id)
                expected = self.palette(theme_id)["nvim"]["colorscheme"]
                self.assertEqual(self.nvim_probe(fragment_probe), expected)
                self.assertEqual(self.nvim_probe(themes_probe), expected)
                if (NVIM_COLORS_SRC / f"{expected}.lua").exists():
                    local_probe = (
                        'vim.opt.runtimepath:append('
                        "vim.fn.expand('~/.config/nvim'))\n"
                        f'vim.cmd("colorscheme {expected}")\n'
                        'io.write(tostring(vim.g.colors_name))'
                    )
                    self.assertEqual(self.nvim_probe(local_probe), expected)

    def test_nvim_sem_fragmento_usa_fallback(self):
        (self.home / ".config/nvim/lua/config").mkdir(parents=True, exist_ok=True)
        probe = self.home / "probe.lua"
        probe.write_text(
            "local specs = dofile(vim.fn.expand("
            "'~/.config/nvim/lua/plugins/themes.lua'))\n"
            "for _, spec in ipairs(specs) do\n"
            "  if spec[1] == 'LazyVim/LazyVim' then\n"
            "    io.write(spec.opts.colorscheme)\n"
            "  end\n"
            "end"
        )
        result = subprocess.run(
            ["nvim", "--headless", "-u", "NONE", "-c", f"luafile {probe}", "+qa"],
            capture_output=True, text=True, timeout=30, env=self.env())
        self.assertEqual(result.stdout.strip(), "rose-pine")


class TestFish(ThemeTestCase):
    def test_fish_syntax_ok_e_le_current(self):
        fish = shutil.which("fish")
        self.assertIsNotNone(fish, "fish nao encontrado para o teste dinamico")
        for theme_id in THEME_IDS:
            with self.subTest(theme=theme_id):
                self.apply_ok(theme_id)
                current = self.home / ".config/fish/themes/current.fish"
                checked = subprocess.run(
                    [fish, "-n", str(current)],
                    capture_output=True, text=True, timeout=30, env=self.env())
                self.assertEqual(checked.returncode, 0, checked.stderr)
                shown = subprocess.run(
                    [fish, "-i", "-c", "echo $fish_color_command"],
                    capture_output=True, text=True, timeout=30,
                    stdin=subprocess.DEVNULL, env=self.env())
                self.assertEqual(shown.returncode, 0, shown.stderr)
                expected = self.palette(theme_id)["tmux"]["accent"]
                self.assertEqual(shown.stdout.strip().splitlines()[-1], expected)


class TestMenuEInstalacao(ThemeTestCase):
    def menu_path(self):
        return f"{self.fakebin}:{self.emptybin}"

    def test_menu_numerado_sem_fzf(self):
        self.assertIsNone(shutil.which("fzf", path=self.menu_path()))
        choice = THEME_IDS.index("dracula") + 1
        result = self.run_set_theme(
            path=self.menu_path(), input_text=f"{choice}\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        state = (self.home / ".local/state/set-theme/current").read_text().strip()
        self.assertEqual(state, "dracula")

    def test_menu_invalido_cancela_sem_aplicar(self):
        result = self.run_set_theme(path=self.menu_path(), input_text="99\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(
            (self.home / ".local/state/set-theme/current").exists())

    def test_run_once_aplica_padrao_e_respeita_escolha(self):
        def run_once():
            return subprocess.run(
                ["sh", str(RUN_ONCE)], capture_output=True, text=True,
                timeout=60, env=self.env())

        result = run_once()
        self.assertEqual(result.returncode, 0, result.stderr)
        state = self.home / ".local/state/set-theme/current"
        self.assertEqual(state.read_text().strip(), "rose-pine")

        self.apply_ok("dracula")
        result = run_once()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(state.read_text().strip(), "dracula")


if __name__ == "__main__":
    unittest.main(verbosity=2)
