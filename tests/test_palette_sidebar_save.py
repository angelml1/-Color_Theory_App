from types import SimpleNamespace

import flet as ft

from components import palette as palette_component
from palette_library import add_palette, load_palettes, subscribe_palettes
from palette_state import Palette
from pages import home


def test_sidebar_save_persists_current_palette_and_notifies(monkeypatch, tmp_path):
    notified = []
    unsubscribe = subscribe_palettes(notified.append)
    path = tmp_path / "palettes.json"
    monkeypatch.setattr(
        palette_component, "load_palettes", lambda: load_palettes(path),
    )
    monkeypatch.setattr(home, "load_palettes", lambda: load_palettes(path))
    monkeypatch.setattr(
        palette_component, "add_palette",
        lambda name, colors: add_palette(name, colors, path),
    )
    # no window in tests: the sidebar Row has no page, so skip the popup message
    monkeypatch.setattr(ft.Row, "page", property(lambda self: None))
    monkeypatch.setattr(palette_component, "toast", lambda page, message: None)
    palette = Palette(colors=["#123456", "#abcdef"])
    home_page = SimpleNamespace(services=[])
    home_view = home.build(palette, home_page)

    sidebar = palette_component.palette_sidebar(palette)
    body = sidebar.controls[1].content  # panel container -> column
    save_button = body.controls[4]
    save_button.on_click(None)
    palette.add("#fedcba")
    save_button.on_click(None)
    palette.remove("#123456")
    save_button.on_click(None)

    expected = [
        {"name": "Palette 3", "colors": ["#abcdef", "#fedcba"]},
        {"name": "Palette 2", "colors": ["#123456", "#abcdef", "#fedcba"]},
        {"name": "Palette 1", "colors": ["#123456", "#abcdef"]},
    ]
    assert load_palettes(path) == expected
    assert notified[-1] == expected
    home_list = home_view.content
    assert home_list.controls[4].value == "Saved palettes (3)"
    saved_names = [
        home_list.controls[6 + index * 2].content.controls[0].controls[0].controls[0].value
        for index in range(3)
    ]
    assert saved_names == ["Palette 3", "Palette 2", "Palette 1"]
    unsubscribe()