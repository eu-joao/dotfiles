#!/usr/bin/env python3
"""Verifica a sincronia de ícones desktop dos apps do brew de ponta a ponta.

Roda o brew-icons num HOME temporário com um prefixo falso do brew:
conferir rewrite de Exec simples, de action e de sh -c intocado;
resolução de Icon para SVG/PNG; cópia marcada criada; entrada manual
sem marcador intocada e não sobrescrita; cópia marcada órfã removida;
segunda execução sem mudanças.

Uso: python3 tests/check_brew_icons.py
"""

import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "dot_local/bin/executable_brew-icons"
HOOK = ROOT / ".chezmoiscripts/run_after_brew-icons.sh"


class BrewIconsTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="brew-icons-test-")
        self.addCleanup(self._tmp.cleanup)
        self.tmp = pathlib.Path(self._tmp.name)

        # Prefixo falso do brew: binarios, .desktop e icones hicolor.
        self.prefix = self.tmp / "prefix"
        (self.prefix / "bin").mkdir(parents=True)
        for binary in ("editorbin", "viewerbin"):
            (self.prefix / "bin" / binary).write_text("#!/bin/sh\n")
        apps = self.prefix / "share" / "applications"
        apps.mkdir(parents=True)
        (self.prefix / "share" / "icons" / "hicolor" / "48x48" / "apps").mkdir(parents=True)
        (self.prefix / "share" / "icons" / "hicolor" / "scalable" / "apps").mkdir(parents=True)
        (self.prefix / "share" / "icons" / "hicolor" / "128x128" / "apps").mkdir(parents=True)

        # PNGs de dois tamanhos para o mesmo nome: o maior deve vencer.
        (self.prefix / "share/icons/hicolor/48x48/apps/iconpng.png").write_bytes(b"png48")
        (self.prefix / "share/icons/hicolor/128x128/apps/iconpng.png").write_bytes(b"png128")
        (self.prefix / "share/icons/hicolor/scalable/apps/iconsvg.svg").write_text("<svg/>")

        (apps / "com.example.Editor.desktop").write_text(
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Editor\n"
            "Exec=editorbin --new-window %F\n"
            "Icon=iconsvg\n"
            "\n"
            "[Desktop Action NewTab]\n"
            "Name=New Tab\n"
            "Exec=viewerbin\n"
        )
        (apps / "com.example.Viewer.desktop").write_text(
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Viewer\n"
            "Exec=sh -c 'viewerbin || true'\n"
            "Icon=iconpng\n"
        )
        (apps / "com.example.Shell.desktop").write_text(
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Shell\n"
            "Exec=sh -c 'echo hi'\n"
            "Icon=sem-arquivo\n"
        )
        (apps / "com.example.Absolute.desktop").write_text(
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Absolute\n"
            "Exec=/usr/bin/already-abs\n"
            "Icon=/usr/share/pixmaps/abs.png\n"
        )

        # HOME temporário com o destino dos .desktop.
        self.home = self.tmp / "home"
        (self.home / ".local/share/applications").mkdir(parents=True)

        # Entrada manual pré-existente, sem marcador, para um arquivo que
        # também aparece na fonte: deve ser respeitada (não sobrescrita).
        self.manual = (
            self.home / ".local/share/applications/com.example.Editor.desktop"
        )
        self.manual.write_text(
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Manual\n"
            "Exec=manual-program\n"
        )

    def run_icons(self):
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env["BREW_PREFIX"] = str(self.prefix)
        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            capture_output=True,
            text=True,
            env=env,
        )

    def read_dest(self, name):
        path = self.home / ".local/share/applications" / name
        return path.read_text(encoding="utf-8", errors="replace")


class TestRewrite(BrewIconsTestCase):
    def test_exec_simples_e_action_viram_absolutos_e_sh_intocado(self):
        result = self.run_icons()
        self.assertEqual(result.returncode, 0, result.stderr)

        editor = self.read_dest("com.example.Editor.desktop")
        self.assertIn(f"Exec={self.prefix}/bin/editorbin --new-window %F", editor)
        self.assertIn(f"Exec={self.prefix}/bin/viewerbin", editor)

        viewer = self.read_dest("com.example.Viewer.desktop")
        self.assertIn("Exec=sh -c 'viewerbin || true'", viewer)

        shell = self.read_dest("com.example.Shell.desktop")
        self.assertIn("Exec=sh -c 'echo hi'", shell)

        absolute = self.read_dest("com.example.Absolute.desktop")
        self.assertIn("Exec=/usr/bin/already-abs", absolute)
        self.assertIn("Icon=/usr/share/pixmaps/abs.png", absolute)


class TestIcon(BrewIconsTestCase):
    def test_icon_svg_preferido_e_png_maior_e_nome_sem_arquivo_intocado(self):
        result = self.run_icons()
        self.assertEqual(result.returncode, 0, result.stderr)

        editor = self.read_dest("com.example.Editor.desktop")
        self.assertIn(
            f"Icon={self.prefix}/share/icons/hicolor/scalable/apps/iconsvg.svg",
            editor,
        )

        viewer = self.read_dest("com.example.Viewer.desktop")
        self.assertIn(
            f"Icon={self.prefix}/share/icons/hicolor/128x128/apps/iconpng.png",
            viewer,
        )

        shell = self.read_dest("com.example.Shell.desktop")
        self.assertIn("Icon=sem-arquivo", shell)


class TestMarker(BrewIconsTestCase):
    def test_copia_marcada_e_criada_com_primeira_linha(self):
        result = self.run_icons()
        self.assertEqual(result.returncode, 0, result.stderr)

        dest = self.home / ".local/share/applications/com.example.Editor.desktop"
        self.assertTrue(dest.is_file())
        first_line = self.read_dest("com.example.Editor.desktop").splitlines()[0]
        self.assertIn("brew-icons", first_line)
        self.assertIn("com.example.Editor.desktop", first_line)

    def test_entrada_manual_sem_marcador_nao_e_sobrescrita(self):
        before = self.manual.read_text()
        result = self.run_icons()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("aviso", result.stderr)
        self.assertIn("manual-entry", result.stderr)
        self.assertEqual(self.manual.read_text(), before)


class TestPruneAndIdempotency(BrewIconsTestCase):
    def test_copia_marcada_orfa_e_removida(self):
        first = self.run_icons()
        self.assertEqual(first.returncode, 0, first.stderr)

        orphan = self.home / ".local/share/applications/com.example.Editor.desktop"
        self.assertTrue(orphan.is_file())
        (self.prefix / "share/applications/com.example.Editor.desktop").unlink()

        second = self.run_icons()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertFalse(orphan.exists())

        # Entrada manual continua intacta e nada sem marcador é removido.
        self.assertTrue(self.manual.is_file())

    def test_segunda_execucao_nao_muda_os_arquivos(self):
        first = self.run_icons()
        self.assertEqual(first.returncode, 0, first.stderr)

        dest_dir = self.home / ".local/share/applications"
        before = {p.name: p.read_bytes() for p in sorted(dest_dir.iterdir())}

        second = self.run_icons()
        self.assertEqual(second.returncode, 0, second.stderr)

        after = {p.name: p.read_bytes() for p in sorted(dest_dir.iterdir())}
        self.assertEqual(before, after)


class TestMissingBrew(BrewIconsTestCase):
    def test_sem_brew_e_sem_override_avisa_e_sai_sem_erro(self):
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env.pop("BREW_PREFIX", None)
        # PATH mínimo, sem brew.
        env["PATH"] = "/usr/bin:/bin"
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            capture_output=True,
            text=True,
            env=env,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("aviso", result.stderr)


class TestHook(BrewIconsTestCase):
    def test_hook_sintaxe_e_executaveis(self):
        syntax = subprocess.run(["sh", "-n", str(HOOK)], capture_output=True, text=True)
        self.assertEqual(syntax.returncode, 0, syntax.stderr)
        self.assertTrue(os.access(SCRIPT, os.X_OK), f"{SCRIPT} sem permissao de execucao")
        self.assertTrue(os.access(HOOK, os.X_OK), f"{HOOK} sem permissao de execucao")


if __name__ == "__main__":
    unittest.main()
