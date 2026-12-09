import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from diagnostics import atlas_comment_proof as proof


class AtlasCommentProofTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name)
        parent = self.project / proof.PARENT
        parent.parent.mkdir(parents=True)
        parent.write_text("extends Node2D\n")
        self.dependencies = {proof.PARENT: proof.file_sha(parent)}
        self.before = proof.EXTENDS + b'\n@export var text = "# inside"\nfunc f():\n\tpass\n'
        self.after = self.before.replace(b"\n", b" # ordinary comment.\n", 1)
        self.tokenizer = Mock(return_value=(b"tokens", b"tokens"))

    def compare(self, before, after):
        return proof.compare(self.project, before, after, self.dependencies, self.tokenizer)

    def test_ordinary_suffix_requires_matching_token_bytes(self):
        self.assertEqual(self.compare(self.before, self.after)["verdict"], "equal")
        self.tokenizer.assert_called_once_with(self.before, self.after)
        self.tokenizer.return_value = (b"before", b"after")
        self.assertEqual(self.compare(self.before, self.after)["verdict"], "unequal")

    def test_code_string_multiline_indentation_annotation_and_line_changes(self):
        cases = (
            (self.before, self.after.replace(b"pass", b"return")),
            (self.before, self.after.replace(b"# inside", b"# changed")),
            (self.before, self.after.replace(b"\tpass", b"    pass")),
            (self.before, self.after.replace(b"@export", b"@onready")),
            (self.before, self.after + b"\n"),
            (self.before, self.after.replace(b"# ordinary", b"# @warning_ignore")),
            (self.before, self.after.replace(b'illustrated_cafe.gd', b'other_cafe.gd')),
            (self.before, self.after.replace(b"\n", b"\r\n")),
            (self.before, self.before),
            (self.before, self.after.replace(b"# ordinary", b"## ordinary")),
            (b'var s = """\n' + self.before + b'"""\n',
             b'var s = """\n' + self.after + b'"""\n'),
        )
        for before, after in cases:
            with self.subTest(after=after):
                self.assertEqual(self.compare(before, after)["verdict"], "unknown")
        self.tokenizer.assert_not_called()

    def test_missing_dependency(self):
        (self.project / proof.PARENT).unlink()
        self.assertEqual(self.compare(self.before, self.after)["verdict"], "unknown")
        self.tokenizer.assert_not_called()

    def test_changed_and_unreviewed_dependencies(self):
        for name in (proof.PARENT, "sibling.gd"):
            dependency = self.project / name
            dependency.write_text("extends Node\n")
            self.dependencies.setdefault(name, proof.file_sha(dependency))
            dependency.write_text("extends Resource\n")
            self.assertEqual(self.compare(self.before, self.after)["verdict"], "unknown")
            dependency.write_text("extends Node2D\n")
        self.dependencies.clear()
        self.assertEqual(self.compare(self.before, self.after)["verdict"], "unknown")
        self.tokenizer.assert_not_called()

    def test_unknown_syntax_or_tokenizer_failure(self):
        self.tokenizer.side_effect = RuntimeError("Unexpected token")
        before = self.before + b"\x00\n"
        after = self.after + b"\x00\n"
        self.assertEqual(self.compare(before, after)["verdict"], "unknown")

    def test_full_verification_runs_for_all_verdicts(self):
        for verdict in ("unknown", "unequal", "equal"):
            with self.subTest(verdict=verdict):
                verify = Mock(return_value=["furniture", "moving", "heads"])
                result = proof.verify_experiment(lambda: {"verdict": verdict}, verify)
                verify.assert_called_once_with()
                self.assertEqual(result["verdict"], verdict)
        with self.assertRaisesRegex(RuntimeError, "parity failed"):
            proof.verify_experiment(lambda: {"verdict": "unknown"},
                                    Mock(side_effect=RuntimeError("parity failed")))


if __name__ == "__main__":
    unittest.main()
