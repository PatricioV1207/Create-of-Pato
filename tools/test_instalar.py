import tempfile
import unittest
from pathlib import Path

from instalar import instalar


def _repo_de_ejemplo(raiz: Path) -> None:
    (raiz / "overlay/kubejs").mkdir(parents=True)
    (raiz / "overlay/kubejs/a.js").write_text("// a\n")
    (raiz / "dev/kubejs/server_scripts/astralplus_dev").mkdir(parents=True)
    (raiz / "dev/kubejs/server_scripts/astralplus_dev/x.js").write_text("// x\n")


class TestInstalar(unittest.TestCase):
    def test_instalar_copia_overlay_y_no_dev(self):
        with tempfile.TemporaryDirectory() as t:
            repo, destino = Path(t) / "repo", Path(t) / "destino"
            _repo_de_ejemplo(repo)
            escritos = instalar(repo, destino, dev=False)
            self.assertTrue((destino / "kubejs/a.js").is_file())
            self.assertFalse((destino / "kubejs/server_scripts/astralplus_dev/x.js").exists())
            self.assertIn(destino / "kubejs/a.js", escritos)

    def test_instalar_dev(self):
        with tempfile.TemporaryDirectory() as t:
            repo, destino = Path(t) / "repo", Path(t) / "destino"
            _repo_de_ejemplo(repo)
            instalar(repo, destino, dev=True)
            self.assertTrue((destino / "kubejs/a.js").is_file())
            self.assertTrue((destino / "kubejs/server_scripts/astralplus_dev/x.js").is_file())

    def test_instalar_solo_dev(self):
        with tempfile.TemporaryDirectory() as t:
            repo, destino = Path(t) / "repo", Path(t) / "destino"
            _repo_de_ejemplo(repo)
            instalar(repo, destino, dev=True, overlay=False)
            self.assertFalse((destino / "kubejs/a.js").exists())
            self.assertTrue((destino / "kubejs/server_scripts/astralplus_dev/x.js").is_file())


if __name__ == "__main__":
    unittest.main()
