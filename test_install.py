"""Verify copies, explicit backups and rollback without touching a user's skill folder."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import install


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "skills root"
        self.target = self.root / "kimframe"
        self.backup = self.root.parent / "backup"
        install.install(self.root)
        (self.target/"local-edit.txt").write_text("keep")

    def test_existing_install_preserved(self):
        with self.assertRaises(SystemExit):
            install.install(self.root)
        self.assertTrue((self.target/"local-edit.txt").exists())

    def test_update(self):
        install.install(self.root, self.backup)
        self.assertTrue((self.backup/"local-edit.txt").exists())
        self.assertTrue((self.target/"scripts/intake.py").exists())
        self.assertTrue((self.target/"scripts/studio.py").exists())
        self.assertTrue((self.target/"references/studio.md").exists())
        self.assertFalse((self.target/"local-edit.txt").exists())

    def test_reject_backup_inside_skills(self):
        with self.assertRaises(SystemExit):
            install.install(self.root, self.target/"backup")
        self.assertTrue(self.target.exists())

    def test_existing_backup(self):
        self.backup.mkdir()
        with self.assertRaises(SystemExit):
            install.install(self.root, self.backup)

    def test_rollback(self):
        rename = Path.rename
        def fail_staging(path, dest):
            if dest == self.target and path != self.backup:
                raise OSError("simulated failure")
            return rename(path,dest)
        with patch.object(Path, "rename", fail_staging):
            with self.assertRaises(OSError):
                install.install(self.root, self.backup)
        self.assertTrue((self.target/"local-edit.txt").exists())

    def test_named_agent_roots(self):
        with patch("install.Path.home", return_value=self.root.parent):
            self.assertEqual(install.agent_root("gemini"), self.root.parent / ".gemini/skills")
            self.assertEqual(install.agent_root("claude"), self.root.parent / ".claude/skills")
        self.assertEqual(install.agent_root("project", self.root.parent), self.root.parent / ".agents/skills")
        with self.assertRaises(SystemExit):
            install.agent_root("project")
        with self.assertRaises(SystemExit):
            install.agent_root("grok")
