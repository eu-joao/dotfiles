#!/usr/bin/env python3
"""Verifica o backup automatico do Brewfile de ponta a ponta.

Roda o brew-backup com um brew falso no PATH e um repo git temporario
com remote local (bare), sem tocar no brew real nem no remote de
verdade: confere o dump, o commit so do Brewfile com push, a mudanca
alheia fora do commit, a segunda execucao sem mudanca, o brew ausente
e outro arquivo ja staged impedindo o commit.

Uso: python3 tests/check_brew.py
"""

import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "dot_local/bin/executable_brew-backup"
HOOK = ROOT / ".chezmoiscripts/run_after_brew-backup.sh"


def run_git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )


class BrewBackupTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="brew-backup-test-")
        self.addCleanup(self._tmp.cleanup)
        self.tmp = pathlib.Path(self._tmp.name)

        # brew falso: copia o conteudo do arquivo de controle para o
        # caminho do --file=, simulando o `brew bundle dump`.
        self.fakebin = self.tmp / "fakebin"
        self.fakebin.mkdir()
        shim = self.fakebin / "brew"
        shim.write_text(
            "#!/bin/sh\n"
            'out=""\n'
            'for arg in "$@"; do\n'
            '    case "$arg" in\n'
            "        --file=*) out=\"${arg#--file=}\" ;;\n"
            "    esac\n"
            "done\n"
            'if [ -z "$out" ]; then\n'
            '    echo "brew falso: argumento --file= ausente" >&2\n'
            "    exit 1\n"
            "fi\n"
            'cat "${FAKE_BREW_CONTENT_FILE:?defina FAKE_BREW_CONTENT_FILE}" > "$out"\n'
        )
        shim.chmod(0o755)

        self.emptybin = self.tmp / "emptybin"
        self.emptybin.mkdir()

        self.content = self.tmp / "fake-brewfile-content"
        self.write_content('brew "git"\nbrew "neovim"\n')

        # Repo temporario com remote bare local e um commit inicial,
        # para o backup ter uma main ja publicada para comparar.
        self.remote = self.tmp / "remote.git"
        subprocess.run(
            ["git", "init", "--bare", "--initial-branch=main", str(self.remote)],
            capture_output=True,
            text=True,
            check=True,
        )
        self.repo = self.tmp / "clone"
        subprocess.run(
            ["git", "clone", str(self.remote), str(self.repo)],
            capture_output=True,
            text=True,
            check=True,
        )
        run_git(self.repo, "config", "user.name", "Teste")
        run_git(self.repo, "config", "user.email", "teste@exemplo.invalid")
        (self.repo / "README.md").write_text("repo de teste\n")
        (self.repo / "other.txt").write_text("original\n")
        run_git(self.repo, "add", "--", "README.md", "other.txt")
        run_git(self.repo, "commit", "-m", "commit inicial")
        run_git(self.repo, "push", "origin", "main")
        self.initial_head = self.git_out("rev-parse", "HEAD")

    def write_content(self, text):
        self.content.write_text(text)

    def git_out(self, *args):
        return run_git(self.repo, *args).stdout.strip()

    def remote_out(self, *args):
        result = subprocess.run(
            ["git", "--git-dir", str(self.remote), *args],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def run_backup(self, path=None):
        env = os.environ.copy()
        if path is None:
            path = f"{self.fakebin}:{os.environ['PATH']}"
        env["PATH"] = path
        env["BREW_BACKUP_REPO"] = str(self.repo)
        env["FAKE_BREW_CONTENT_FILE"] = str(self.content)
        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            capture_output=True,
            text=True,
            env=env,
        )

    def no_brew_path(self):
        # Sem nenhum brew no PATH: soh os diretorios padrao do sistema.
        return f"{self.emptybin}:/usr/bin:/bin"

    def head_files(self):
        out = self.git_out("show", "--name-only", "--format=", "HEAD")
        return sorted(line for line in out.splitlines() if line.strip())


class TestBrewBackup(BrewBackupTestCase):
    def test_dump_gera_brewfile_commita_so_ele_e_faz_push(self):
        result = self.run_backup()

        self.assertEqual(result.returncode, 0, result.stderr)
        brewfile = self.repo / "Brewfile"
        self.assertTrue(brewfile.is_file())
        self.assertEqual(brewfile.read_text(), 'brew "git"\nbrew "neovim"\n')
        self.assertEqual(self.git_out("log", "--format=%s", "-1"), "atualiza Brewfile")
        self.assertEqual(self.head_files(), ["Brewfile"])
        self.assertEqual(self.remote_out("rev-parse", "main"), self.git_out("rev-parse", "HEAD"))
        self.assertEqual(
            self.remote_out("show", "main:Brewfile"),
            'brew "git"\nbrew "neovim"',
        )

    def test_mudanca_alheia_fica_fora_do_commit(self):
        (self.repo / "other.txt").write_text("mudanca alheia nao staged\n")
        (self.repo / "stray.txt").write_text("arquivo novo alheio\n")
        self.write_content('brew "git"\nbrew "neovim"\nbrew "fzf"\n')

        result = self.run_backup()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.head_files(), ["Brewfile"])
        self.assertEqual(self.git_out("show", "HEAD:Brewfile").count("brew "), 3)
        status = self.git_out("status", "--porcelain")
        self.assertIn("other.txt", status)
        self.assertIn("stray.txt", status)
        self.assertEqual(self.remote_out("rev-parse", "main"), self.git_out("rev-parse", "HEAD"))

    def test_segunda_execucao_sem_mudanca_nao_commita(self):
        first = self.run_backup()
        self.assertEqual(first.returncode, 0, first.stderr)
        head_after_first = self.git_out("rev-parse", "HEAD")
        self.assertNotEqual(head_after_first, self.initial_head)

        second = self.run_backup()

        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.git_out("rev-parse", "HEAD"), head_after_first)

    def test_sem_brew_avisa_e_sai_sem_erro(self):
        result = self.run_backup(path=self.no_brew_path())

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("brew", result.stderr)
        self.assertIn("aviso", result.stderr)
        self.assertFalse((self.repo / "Brewfile").exists())
        self.assertEqual(self.git_out("rev-parse", "HEAD"), self.initial_head)

    def test_outro_arquivo_staged_impede_commit(self):
        (self.repo / "other.txt").write_text("mudanca staged alheia\n")
        run_git(self.repo, "add", "--", "other.txt")
        self.write_content('brew "git"\nbrew "neovim"\nbrew "fzf"\n')

        result = self.run_backup()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("staged", result.stderr)
        self.assertEqual(self.git_out("rev-parse", "HEAD"), self.initial_head)
        staged = self.git_out("diff", "--cached", "--name-only")
        self.assertEqual(staged.splitlines(), ["other.txt"])


class TestHook(BrewBackupTestCase):
    def test_hook_existe_e_roda_sem_brew(self):
        self.assertTrue(HOOK.is_file())
        syntax = subprocess.run(["sh", "-n", str(HOOK)], capture_output=True, text=True)
        self.assertEqual(syntax.returncode, 0, syntax.stderr)

        home = self.tmp / "home"
        local_bin = home / ".local/bin"
        local_bin.mkdir(parents=True)
        deployed = local_bin / "brew-backup"
        shutil.copyfile(SCRIPT, deployed)
        deployed.chmod(0o755)

        env = os.environ.copy()
        env["HOME"] = str(home)
        env["PATH"] = self.no_brew_path()
        env["BREW_BACKUP_REPO"] = str(self.repo)
        env["FAKE_BREW_CONTENT_FILE"] = str(self.content)
        result = subprocess.run(
            ["sh", str(HOOK)],
            capture_output=True,
            text=True,
            env=env,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("brew", result.stderr)

    def test_scripts_executaveis(self):
        self.assertTrue(os.access(SCRIPT, os.X_OK), f"{SCRIPT} sem permissao de execucao")
        self.assertTrue(os.access(HOOK, os.X_OK), f"{HOOK} sem permissao de execucao")


if __name__ == "__main__":
    unittest.main()
