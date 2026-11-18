"""Exercise Agent split selection with synthetic public data, before model imports."""
import asyncio
import builtins
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import single_agent


class BeforeModelImport(Exception):
    pass


class AgentSplitTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        for split, case in (("train", "C90"), ("test", "C91")):
            folder = self.root / "gold" / split
            folder.mkdir(parents=True)
            (folder / "cases_public.jsonl").write_text(json.dumps(
                {"case_id": case, "snapshot_id": "synthetic", "split": split, "question": "Synthetic question"}),
                encoding="utf-8")
        self.root_patch = patch.object(single_agent, "ROOT", self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)

    def test_only_selected_public_file_is_read_before_model_setup(self):
        original_read, original_import = Path.read_text, builtins.__import__

        def stop_import(name, *args, **kwargs):
            if name == "litellm":
                raise BeforeModelImport()
            return original_import(name, *args, **kwargs)

        for options, case, split in (({}, "C90", "train"), ({"split": "train"}, "C90", "train"),
                                      ({"split": "test"}, "C91", "test")):
            with self.subTest(options=options):
                paths = []

                def read(path, *args, **kwargs):
                    paths.append(path)
                    self.assertEqual(path, self.root / "gold" / split / "cases_public.jsonl")
                    return original_read(path, *args, **kwargs)

                with patch.object(Path, "read_text", new=read), patch("builtins.__import__", side_effect=stop_import):
                    with self.assertRaises(BeforeModelImport):
                        asyncio.run(single_agent.investigate(case, self.root / "unused.duckdb", self.root / "unused", **options))
                self.assertEqual(len(paths), 1)
                self.assertFalse((self.root / "unused").exists())

    def test_case_from_other_split_is_rejected(self):
        for case, split in (("C90", "test"), ("C91", "train")):
            with self.subTest(case=case, split=split), self.assertRaises(ValueError):
                asyncio.run(single_agent.investigate(case, self.root / "unused.duckdb", self.root / "unused", split=split))

    def test_invalid_split_rejected_before_file_access(self):
        with patch.object(Path, "read_text") as read:
            with self.assertRaises(ValueError):
                asyncio.run(single_agent.investigate("C90", self.root / "unused.duckdb", self.root / "unused", split="../test"))
            read.assert_not_called()


if __name__ == "__main__":
    unittest.main()
