"""Offline navigation checks for tracked Markdown and required entry points.

Supports single-line inline Markdown links and images with plain or angle-bracket
destinations and optional quoted titles. Use percent encoding for spaces and
parentheses in plain destinations. Fragments support plain ATX headings, repeated
heading suffixes and standalone HTML anchors with quoted id/name attributes.
Reference and multiline links, nested or escaped labels, escaped destinations,
HTML links, Setext or formatted headings, fragments on directories or
non-Markdown files, and nested or indented code blocks are outside this checker.
It ignores single-line inline code, top-level fenced examples and HTML comments.
"""

from html import unescape
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
DOCS_FILES = {"README.md", "roadmap.md"}
DOCS_SECTIONS = {"design", "development", "art-audio", "testing", "release", "story"}
NAVIGATION = (
    "README.md", "AGENTS.md", "docs/README.md",
    *(f"docs/{section}/README.md" for section in sorted(DOCS_SECTIONS)),
    "tools/README.md", "tests/README.md",
    "docs/design/music-catalog-config.md", "docs/design/ui-ux-design-system.md",
    "docs/testing/manual-ground-cleanup.md", "docs/testing/memory-regression.md",
    "docs/development/stove-work-reservation.md", "docs/release/qualified-artifact-reuse.md",
    "docs/art-audio/AUDIO_BIBLE.md", "docs/art-audio/ART_BIBLE.md",
    *(f".agents/skills/game-{domain}-{role}/SKILL.md"
      for domain in ("art", "music") for role in ("production", "review")),
)

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE = r"(?<!\\)(?P<ticks>`+)(?!`).*?(?<!`)(?P=ticks)(?!`)"
COMMENT_OR_CODE = re.compile(INLINE_CODE + r"|<!--")
TOKEN = re.compile(
    r"(?<!\\)!?\[[^\[\]\n]*\]\([ \t]*(?:<(?P<angle>[^<>]*)>|(?P<plain>[^\s()<>]*))"
    r"""(?:[ \t]+(?:"[^"]*"|'[^']*'))?[ \t]*\)"""
    r"|" + INLINE_CODE
)
HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)\s*$")
EXPLICIT_ANCHOR = re.compile(r"""^\s*<a (?:id|name)=(["'])([^"']+)\1></a>\s*$""")


def prose_lines(content):
    fence = ""
    in_comment = False
    for number, line in enumerate(content.splitlines(), 1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            continue
        if not in_comment and marker and (marker[1][0] == "~" or "`" not in marker[2]):
            fence = marker[1]
            continue

        # Fence contents are literal; in prose, matched code spans are literal.
        # Keep the original line number and do not join text across a comment.
        visible = []
        cursor = 0
        while cursor < len(line):
            if in_comment:
                close = line.find("-->", cursor)
                if close < 0:
                    break
                in_comment = False
                cursor = close + 3
            else:
                token = COMMENT_OR_CODE.search(line, cursor)
                if token is None:
                    visible.append(line[cursor:])
                    break
                if token["ticks"]:
                    visible.append(line[cursor:token.end()])
                else:
                    visible.extend((line[cursor:token.start()], " "))
                    in_comment = True
                cursor = token.end()
        yield number, "".join(visible)


def markdown_anchors(content):
    anchors = set()
    heading_ids = set()
    for _, line in prose_lines(content):
        explicit = EXPLICIT_ANCHOR.match(line)
        if explicit:
            anchors.add(explicit[2])
        heading = HEADING.match(line)
        if heading:
            title = re.sub(r"[ \t]+#+$", "", unescape(heading[1]))
            base = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            slug = base
            suffix = 1
            while slug in heading_ids:
                slug = f"{base}-{suffix}"
                suffix += 1
            heading_ids.add(slug)
    return anchors | heading_ids


def tracked_navigation_errors(root, required=NAVIGATION):
    # Use the Git spelling on case-insensitive hosts too. A private local
    # document or an untracked asset cannot satisfy a link in the repository.
    data = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    files = set(data.decode("utf-8").split("\0")) - {""}
    targets = files | {str(parent) for name in files for parent in PurePosixPath(name).parents}
    pages = {name for name in files if name.lower().endswith(".md")}
    for name in sorted(pages | set(required)):
        if name not in files:
            yield f"{name}:1: missing tracked navigation page"
        else:
            yield from navigation_errors(root, name, targets)


def navigation_errors(root, source, targets=None):
    source_path = root / source
    if not source_path.is_file():
        yield f"{source}:1: missing navigation page"
        return
    root = root.resolve()
    anchor_cache = {}
    for number, line in prose_lines(source_path.read_text(encoding="utf-8")):
        for token in TOKEN.finditer(line):
            if token["ticks"]:
                continue
            target = token["angle"] if token["angle"] is not None else token["plain"]
            location = f"{source}:{number}: {target!r}"
            try:
                url = urlsplit(unescape(target))
            except ValueError:
                yield f"{location}: invalid link destination"
                continue
            if url.scheme or url.netloc:
                continue
            decoded = unquote(url.path)
            if decoded.startswith("/"):
                relative = posixpath.normpath(decoded.lstrip("/"))
            elif decoded:
                relative = posixpath.normpath(posixpath.join(posixpath.dirname(source), decoded))
            else:
                relative = source
            path = root / relative
            if not path.resolve().is_relative_to(root) or not path.exists():
                yield f"{location}: missing repository path {relative!r}"
                continue
            if targets is not None and relative not in targets:
                yield f"{location}: untracked or differently cased path {relative!r}"
                continue
            if url.fragment and path.suffix.lower() == ".md" and path.is_file():
                if path not in anchor_cache:
                    anchor_cache[path] = markdown_anchors(path.read_text(encoding="utf-8"))
                if unquote(url.fragment) not in anchor_cache[path]:
                    yield f"{location}: missing Markdown anchor in {relative!r}"


def docs_layout_errors(root):
    tracked = subprocess.check_output(["git", "ls-files", "-z", "--", "docs"], cwd=root)
    entries = set()
    for name in tracked.decode("utf-8").split("\0"):
        if not name:
            continue
        parts = PurePosixPath(name).parts
        if len(parts) == 2 and parts[1] in DOCS_FILES:
            entries.add(parts[1])
        elif len(parts) > 2 and parts[1] in DOCS_SECTIONS:
            entries.add(parts[1])
        else:
            yield f"{name}: unexpected tracked docs-root entry"
    for entry in sorted((DOCS_FILES | DOCS_SECTIONS) - entries):
        yield f"docs/{entry}: missing tracked docs-root entry"


class DocumentationNavigationTests(unittest.TestCase):
    def test_maintained_navigation(self):
        errors = list(tracked_navigation_errors(ROOT))
        self.assertEqual(errors, [], "\n".join(errors))

    def test_tracked_docs_layout(self):
        errors = list(docs_layout_errors(ROOT))
        self.assertEqual(errors, [], "\n".join(errors))


class DocumentationNavigationFixtures(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def write(self, name, content=""):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_valid_file_and_fragments(self):
        self.write("guide page.md", "## Café & Tea\n## Café & Tea\n<a name=\"stable\"></a>\n")
        self.write(
            "README.md",
            "## Here\n[Same page](#here) [Guide](<guide page.md#caf%C3%A9--tea-1>)\n"
            "[Explicit](guide%20page.md#stable) [File](/guide%20page.md \"Guide\")\n"
            "[External](https://example.invalid/missing#missing)\n",
        )
        self.assertEqual(list(navigation_errors(self.root, "README.md")), [])

    def test_missing_file_and_anchor_report_line_and_target(self):
        self.write("docs/guide.md", "## Real\n\n~~~markdown\n## Example\n~~~\n")
        self.write("README.md", "# Home\n[File](docs/missing.md) [Anchor](docs/guide.md#example)\n")
        self.assertEqual(list(navigation_errors(self.root, "README.md")), [
            "README.md:2: 'docs/missing.md': missing repository path 'docs/missing.md'",
            "README.md:2: 'docs/guide.md#example': missing Markdown anchor in 'docs/guide.md'",
        ])

    def test_fenced_and_inline_examples_are_ignored(self):
        self.write("README.md", (
            "````markdown\n[Example](missing.md)\n```\n[Still fenced](missing.md)\n````\n"
            "~~~markdown\n[Example](missing.md)\n~~~\n`[Literal](missing.md)`\n"
            "[Self](README.md)\n"
        ))
        self.assertEqual(list(navigation_errors(self.root, "README.md")), [])

    def test_literal_comment_delimiters_do_not_hide_broken_prose_links(self):
        self.write("README.md", (
            "~~~text\n<!--\n~~~\n[After fence](missing-fence.md)\n"
            "~~~text\n-->\n~~~\n"
            "`<!--` [After inline code](missing-inline.md) `-->`\n"
        ))
        self.assertEqual(list(navigation_errors(self.root, "README.md")), [
            "README.md:4: 'missing-fence.md': missing repository path 'missing-fence.md'",
            "README.md:8: 'missing-inline.md': missing repository path 'missing-inline.md'",
        ])

    def test_fence_markers_inside_comments_do_not_open_fences(self):
        self.write("README.md", (
            "<!--\n~~~text\n[Hidden](ignored.md)\n-->\n"
            "## Visible\n[Existing](#visible) [Missing](missing.md)\n"
        ))
        self.assertEqual(list(navigation_errors(self.root, "README.md")), [
            "README.md:6: 'missing.md': missing repository path 'missing.md'",
        ])

    def test_nested_navigation_uses_tracked_names_and_keeps_required_pages(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        page = "docs/design/索引.md"
        self.write(page, "[OK](Guide.md#sample) [local](draft.md) [wrong](guide.md) [folder](..)\n")
        self.write("docs/design/Guide.md", "# Sample\n")
        self.write("docs/design/draft.md")
        self.write("README.md")
        subprocess.run(["git", "add", "--", page, "docs/design/Guide.md"], cwd=self.root, check=True)
        errors = list(tracked_navigation_errors(self.root, ("README.md",)))
        self.assertEqual(len(errors), 3, errors)
        self.assertIn("README.md:1: missing tracked navigation page", errors)
        for link in ("draft.md", "guide.md"):
            self.assertTrue(any(e.startswith(f"{page}:1: '{link}'") for e in errors), errors)

    def test_unexpected_tracked_layout_entry(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        for name in DOCS_FILES:
            self.write(f"docs/{name}")
        for name in DOCS_SECTIONS:
            self.write(f"docs/{name}/README.md")
        subprocess.run(["git", "add", "--", "docs"], cwd=self.root, check=True)
        self.write("docs/stray/receipt.md")
        self.assertEqual(list(docs_layout_errors(self.root)), [])
        subprocess.run(["git", "add", "--", "docs/stray/receipt.md"], cwd=self.root, check=True)
        self.assertEqual(list(docs_layout_errors(self.root)), [
            "docs/stray/receipt.md: unexpected tracked docs-root entry",
        ])
