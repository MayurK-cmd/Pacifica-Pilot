"""
Regression tests for the Claude Code-style slash menu in the Textual TUI.

Drives the real app headless via Textual's pilot:
- input is focused on launch so "/" works immediately
- "/" shows all 20 commands in a dropdown above the input
- typing filters fuzzily, Enter completes with a trailing space
- plain chat text never triggers the menu
"""

import asyncio

from textual.widgets import Input

from pacificapilot.ui.tui.app import PacificaPilotApp
from pacificapilot.ui.tui.input_bar import SLASH_COMMANDS, SlashCommandAutoComplete


def _run(coro):
    return asyncio.run(coro)


class TestSlashMenu:
    def test_input_focused_on_launch(self):
        async def go():
            app = PacificaPilotApp()
            async with app.run_test(size=(120, 40)):
                await asyncio.sleep(0)
                return app.query_one("#input-field", Input).has_focus

        assert _run(go()) is True

    def test_slash_shows_all_commands_above_input(self):
        async def go():
            app = PacificaPilotApp()
            async with app.run_test(size=(120, 40)) as pilot:
                await pilot.pause()
                inp = app.query_one("#input-field", Input)
                ac = app.query_one(SlashCommandAutoComplete)
                await pilot.press("/")
                await pilot.pause()
                return (
                    ac.display,
                    ac.option_list.option_count,
                    ac.absolute_offset.y < inp.cursor_screen_offset.y,
                )

        display, count, above = _run(go())
        assert display is True
        assert count == len(SLASH_COMMANDS) == 20
        assert above is True

    def test_menu_is_compact_and_command_first(self):
        """Small box above input: ~3 rows; each row starts with the command."""

        async def go():
            app = PacificaPilotApp()
            async with app.run_test(size=(120, 40)) as pilot:
                await pilot.pause()
                ac = app.query_one(SlashCommandAutoComplete)
                await pilot.press("/")
                await pilot.pause()
                first = ac.option_list.get_option_at_index(0).prompt
                plain = first.plain if hasattr(first, "plain") else first
                # walk to the last item to prove all are reachable by scrolling
                for _ in range(19):
                    await pilot.press("down")
                    await pilot.pause()
                return ac.outer_size.height, plain, ac.option_list.highlighted

        height, first_row, highlighted = _run(go())
        assert height <= 6  # 3 rows + border, not a full-height list
        assert first_row.startswith("/config")
        assert "View or edit settings" in first_row
        assert highlighted == 19

    def test_typing_filters_and_enter_completes(self):
        async def go():
            app = PacificaPilotApp()
            async with app.run_test(size=(120, 40)) as pilot:
                await pilot.pause()
                inp = app.query_one("#input-field", Input)
                ac = app.query_one(SlashCommandAutoComplete)
                await pilot.press("/", "s", "t", "a")
                await pilot.pause()
                filtered = ac.option_list.option_count
                await pilot.press("enter")
                await pilot.pause()
                return filtered, inp.value, ac.display

        count, value, display = _run(go())
        assert 0 < count < len(SLASH_COMMANDS)  # narrows the list
        assert value == "/status "  # best match completes, description-free
        assert display is False

    def test_plain_text_hides_menu(self):
        async def go():
            app = PacificaPilotApp()
            async with app.run_test(size=(120, 40)) as pilot:
                await pilot.pause()
                ac = app.query_one(SlashCommandAutoComplete)
                await pilot.press("h", "i")
                await pilot.pause()
                return ac.display

        assert _run(go()) is False
