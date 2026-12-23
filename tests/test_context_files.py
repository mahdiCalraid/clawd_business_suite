import tempfile
import unittest
from pathlib import Path

from daemon.core.context import build_public_context
from daemon.readers.context_files import MAX_CONTEXT_FILE_BYTES, load_context_files


class ContextFilesTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.workspace = Path(directory.name) / "workspace"
        self.context = self.workspace / "context"
        self.context.mkdir(parents=True)

    def test_only_declared_workspace_files_are_added_to_the_prompt(self):
        reference = self.context / "notes" / "policy.md"
        reference.parent.mkdir()
        reference.write_text("Ask for a review before sharing.", encoding="utf-8")
        (self.context / "unlisted.txt").write_text("unlisted marker", encoding="utf-8")
        sources = load_context_files(str(self.workspace), ["notes/policy.md"])
        self.assertEqual({"context/notes/policy.md": "Ask for a review before sharing."}, sources)
        prompt = build_public_context(str(self.workspace), "demo", "Summarize", context_files=sources)
        self.assertIn("Ask for a review before sharing.", prompt)
        self.assertIn("context/notes/policy.md", prompt)
        self.assertIn("reference data", prompt)
        self.assertNotIn("unlisted marker", prompt)

    def test_invalid_paths_and_manifest_entries_are_rejected(self):
        (self.context / "valid.md").touch()
        for paths in (
            "valid.md",
            None,
            [42],
            ["../other.md"],
            ["notes/../../other.md"],
            ["/tmp/other.md"],
            [".private.txt"],
            ["private.pdf"],
            ["missing.txt"],
            ["valid.md", "./valid.md"],
            ["valid.md"] * 5,
        ):
            with self.subTest(paths=paths):
                with self.assertRaises(ValueError):
                    load_context_files(str(self.workspace), paths)

    def test_symlink_and_symlinked_directory_cannot_supply_sources(self):
        external = self.workspace.parent / "other"
        external.mkdir()
        target = external / "other.md"
        target.write_text("outside workspace", encoding="utf-8")
        (self.context / "linked.md").symlink_to(target)
        (self.context / "linked-dir").symlink_to(external, target_is_directory=True)
        for path in ("linked.md", "linked-dir/other.md"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                load_context_files(str(self.workspace), [path])

    def test_symlinked_context_root_is_rejected(self):
        self.context.rmdir()
        other = self.workspace.parent / "other"
        other.mkdir()
        (other / "reference.txt").touch()
        self.context.symlink_to(other, target_is_directory=True)
        with self.assertRaises(ValueError):
            load_context_files(str(self.workspace), ["reference.txt"])

    def test_file_contents_obey_size_and_encoding_limits(self):
        source = self.context / "source.txt"
        source.write_bytes(b"a" * MAX_CONTEXT_FILE_BYTES)
        sources = load_context_files(str(self.workspace), ["source.txt"])
        self.assertEqual(MAX_CONTEXT_FILE_BYTES, len(sources["context/source.txt"]))
        for data in (b"a" * (MAX_CONTEXT_FILE_BYTES + 1), b"\xff"):
            with self.subTest(size=len(data)):
                source.write_bytes(data)
                with self.assertRaises(ValueError):
                    load_context_files(str(self.workspace), ["source.txt"])


if __name__ == "__main__":
    unittest.main()
