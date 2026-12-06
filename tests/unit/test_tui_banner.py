"""Tests for the termcn BigText-style startup banner renderer."""

from pacificapilot.ui.tui.banner import banner_lines, render_big_text


class TestBanner:
    def test_five_rows(self):
        assert len(banner_lines("PACIFICA PILOT")) == 5

    def test_all_rows_same_width(self):
        lines = banner_lines("PACIFICA PILOT")
        widths = {len(line) for line in lines}
        assert len(widths) == 1

    def test_uses_block_fill(self):
        out = render_big_text("HI")
        assert "\u2588" in out  # full block present
        assert "#" not in out  # template markers replaced

    def test_unknown_chars_render_blank(self):
        plain = render_big_text("!!!")
        assert plain.replace(" ", "").replace("\n", "") == ""

    def test_deterministic(self):
        assert render_big_text("BTC") == render_big_text("BTC")

    def test_word_gap_wider_than_glyph_gap(self):
        # "A B" -> glyph(5) + word gap(3) + glyph(5) = 13 cols
        lines = banner_lines("A B")
        assert all(len(line) == 13 for line in lines)
