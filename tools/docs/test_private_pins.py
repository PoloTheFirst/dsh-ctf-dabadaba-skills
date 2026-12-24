"""Synthetic checks for local-only prompt provenance. Run at DSH repository root."""

import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path

from private_pins import ARCHIVE, PINS, git, verify


class Checks(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve()
        self.source = self.root / "source"
        self.dest = self.root / "dest"
        for place in [self.source, self.dest]:
            (place / ARCHIVE.parent).mkdir(parents=True)
            git(place, "init", "-q")
            (place / ".gitignore").write_text(f"{ARCHIVE}/\n")
            (place / PINS).write_text(
                "".join(
                    f"local/{key}.md {hashlib.sha256(key.encode()).hexdigest()}\n" for key in ["one", "two"]
                )
            )
            git(place, "add", "--", ".gitignore", str(PINS))
            git(
                place,
                "-c",
                "user.email=metadata@example.org",
                "-c",
                "user.name=Fixture",
                "commit",
                "--no-gpg-sign",
                "-qm",
                "metadata",
            )
        self.private = self.source / ARCHIVE
        self.private.mkdir()
        for key in ["one", "two"]:
            (self.private / f"{key}.md").write_text(key)

    def test_verify_without_restore(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            verify(self.dest)
        self.assertFalse((self.dest / ARCHIVE).exists())

    def test_restore_then_check_repeat(self):
        self.assertEqual(verify(self.dest, self.source), 2)
        self.assertEqual(verify(self.dest), 2)
        before = (self.dest / ARCHIVE / "one.md").stat()
        self.assertEqual(before.st_mode & 0o777, 0o600)
        self.assertEqual(verify(self.dest, self.source), 2)
        self.assertEqual((self.dest / ARCHIVE / "one.md").stat().st_ino, before.st_ino)
        self.assertEqual(git(self.dest, "status", "--porcelain"), b"")

    def test_mismatch_copies_nothing(self):
        (self.private / "two.md").write_text("changed")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            verify(self.dest, self.source)
        self.assertFalse((self.dest / ARCHIVE).exists())

    def test_preserve_local_edit(self):
        target = self.dest / ARCHIVE / "two.md"
        target.parent.mkdir()
        target.write_text("keep")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            verify(self.dest, self.source)
        self.assertEqual(target.read_text(), "keep")

    def test_changed_manifest(self):
        (self.dest / PINS).write_text("changed")
        with self.assertRaisesRegex(ValueError, "committed"):
            verify(self.dest, self.source)

    def test_reject_tracked_source(self):
        git(self.source, "add", "-f", "--", str(ARCHIVE / "one.md"))
        with self.assertRaisesRegex(ValueError, "Tracked"):
            verify(self.dest, self.source)
        self.assertFalse((self.dest / ARCHIVE).exists())

    def test_reject_symlink(self):
        (self.dest / ARCHIVE).symlink_to(self.private)
        with self.assertRaisesRegex(ValueError, "symlink"):
            verify(self.dest, self.source)

    def test_reject_unignored(self):
        (self.dest / ".gitignore").write_text("")
        with self.assertRaises(subprocess.CalledProcessError):
            verify(self.dest, self.source)
        self.assertFalse((self.dest / ARCHIVE).exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
