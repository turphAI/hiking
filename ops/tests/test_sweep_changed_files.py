"""--porcelain's first column can be a space; the first path must not lose a
character (sweep-first-changed-file-path-truncated)."""
import subprocess

from ops import sweep


def test_first_unstaged_modification_keeps_its_whole_path(tmp_path):
    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)
    git("init", "-q")
    (tmp_path / "backend").mkdir()
    (tmp_path / "backend" / "a.py").write_text("1\n")
    git("add", "-A")
    git("commit", "-qm", "x")
    (tmp_path / "backend" / "a.py").write_text("2\n")

    assert sweep.changed_files_all(tmp_path) == {"backend/a.py"}
