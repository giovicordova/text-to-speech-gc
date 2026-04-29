import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.markdown_strip import (  # noqa: E402
    DEFAULT_MAX_CHARS,
    TRUNCATION_SUFFIX,
    prepare_for_speech,
    soft_cap,
    strip_markdown,
)


def test_empty():
    assert strip_markdown("") == ""
    assert prepare_for_speech("") == ""


def test_plain_passthrough():
    assert strip_markdown("Hello world.") == "Hello world."


def test_fenced_code_dropped():
    md = "Here's a fix.\n\n```python\nprint('boom')\n```\n\nThat's it."
    out = strip_markdown(md)
    assert "print" not in out
    assert "Here's a fix." in out
    assert "That's it." in out


def test_inline_code_dropped():
    out = strip_markdown("Run `npm test` to verify.")
    assert "npm" not in out
    assert "Run" in out and "to verify" in out


def test_headings_stripped():
    out = strip_markdown("# Title\n\nBody text here.\n\n## Sub\n\nMore.")
    assert "#" not in out
    assert "Title" in out and "Body text here." in out


def test_links_keep_text_drop_url():
    out = strip_markdown("See [the docs](https://example.com/x) please.")
    assert "https" not in out
    assert "the docs" in out


def test_bare_urls_dropped():
    out = strip_markdown("Visit https://example.com/foo for more.")
    assert "https" not in out
    assert "Visit" in out and "for more" in out


def test_bold_italic_stripped():
    out = strip_markdown("This is **very** important and *quite* clear.")
    assert "*" not in out and "_" not in out
    assert "very" in out and "quite" in out


def test_lists_unbulleted():
    md = "- one\n- two\n- three"
    out = strip_markdown(md)
    assert "- " not in out
    assert "one" in out and "three" in out


def test_emoji_dropped():
    out = strip_markdown("All good ✅ now 🚀.")
    assert "✅" not in out and "🚀" not in out
    assert "All good" in out


def test_table_collapsed():
    md = "| a | b |\n| - | - |\n| 1 | 2 |"
    out = strip_markdown(md)
    assert "|" not in out
    assert "-" not in out or "1" in out


def test_image_alt_kept():
    out = strip_markdown("Look ![a cat](cat.png) here.")
    assert "cat.png" not in out
    assert "a cat" in out


def test_blockquote_stripped():
    out = strip_markdown("> wisdom\n> more wisdom")
    assert ">" not in out
    assert "wisdom" in out


def test_html_tags_dropped():
    out = strip_markdown("Hello <b>bold</b> world.")
    assert "<" not in out and ">" not in out
    assert "bold" in out


def test_soft_cap_under_limit():
    text = "Short."
    assert soft_cap(text, 100) == "Short."


def test_soft_cap_at_sentence():
    text = "First sentence here. Second sentence here. Third sentence here. Fourth sentence here."
    capped = soft_cap(text, 50)
    assert capped.endswith(TRUNCATION_SUFFIX)
    head = capped[: -len(TRUNCATION_SUFFIX)]
    assert head.endswith(".")
    assert len(head) <= 50


def test_soft_cap_no_sentence_falls_back_to_word():
    text = "abcdef ghijkl mnopqr stuvwx yz123"
    capped = soft_cap(text, 15)
    assert capped.endswith(TRUNCATION_SUFFIX)
    assert " " in capped[: -len(TRUNCATION_SUFFIX)]


def test_prepare_for_speech_full():
    md = (
        "# Plan\n\n"
        "Here is **what** I'll do:\n\n"
        "- step one\n- step two\n\n"
        "```bash\nrm -rf /\n```\n\n"
        "See [docs](https://example.com) ✅.\n"
    )
    out = prepare_for_speech(md, max_chars=DEFAULT_MAX_CHARS)
    assert "rm -rf" not in out
    assert "https" not in out
    assert "*" not in out and "#" not in out
    assert "what" in out and "step one" in out and "docs" in out
    assert "✅" not in out
