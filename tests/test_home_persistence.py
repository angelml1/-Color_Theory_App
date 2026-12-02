import asyncio
from copy import deepcopy
from io import BytesIO
from types import SimpleNamespace

from PIL import Image

from palette_state import Palette
from pages import home


def test_palette_jpeg_contains_saved_colors():
    data = home.palette_jpeg("Evening", ["#123456", "#abcdef"])
    image = Image.open(BytesIO(data))

    assert image.format == "JPEG"
    assert image.mode == "RGB"
    assert image.width >= 520
    assert max(abs(a - b) for a, b in zip(image.getpixel((94, 130)), (18, 52, 86))) <= 2


def test_export_button_downloads_jpg(monkeypatch):
    monkeypatch.setattr(
        home, "load_palettes",
        lambda: [{"name": "Evening Palette", "colors": ["#123456", "#abcdef"]}],
    )
    page = SimpleNamespace(services=[])
    root = home.build(Palette(), page)
    picker = page.services[0]
    calls = []

    async def save_file(**kwargs):
        calls.append(kwargs)
        return "Evening_Palette.jpg"

    monkeypatch.setattr(picker, "save_file", save_file)
    saved_row = root.content.controls[6]
    download_button = saved_row.content.controls[-2]
    asyncio.run(download_button.on_click(None))

    assert calls[0]["file_name"] == "Evening_Palette.jpg"
    assert calls[0]["allowed_extensions"] == ["jpg", "jpeg"]
    assert Image.open(BytesIO(calls[0]["src_bytes"])).format == "JPEG"


def test_home_saved_palette_is_available_after_rebuild(monkeypatch):
    stored = [{"name": "Evening", "colors": ["#123456", "#abcdef"]}]
    monkeypatch.setattr(home, "load_palettes", lambda: deepcopy(stored))
    monkeypatch.setattr(home, "save_palettes",
                        lambda palettes: stored.__setitem__(slice(None), deepcopy(palettes)))

    rebuilt = home.build(Palette(), SimpleNamespace(services=[]))
    rebuilt_list = rebuilt.content
    assert rebuilt_list.controls[4].value == "Saved palettes (1)"
    assert rebuilt_list.controls[5].visible is False
    name_row = rebuilt_list.controls[6].content.controls[0].controls[0]
    assert name_row.controls[0].value == "Evening"


def test_saved_palette_name_can_be_renamed_and_persisted(monkeypatch):
    stored = [{"name": "Evening", "colors": ["#123456", "#abcdef"]}]
    monkeypatch.setattr(home, "load_palettes", lambda: deepcopy(stored))
    monkeypatch.setattr(home, "save_palettes",
                        lambda palettes: stored.__setitem__(slice(None), deepcopy(palettes)))

    root = home.build(Palette(), SimpleNamespace(services=[]))
    list_view = root.content
    row = list_view.controls[6].content.controls[0].controls[0]
    row.controls[1].on_click(None)
    row.controls[2].value = "Night"
    row.controls[3].on_click(None)

    assert stored == [{"name": "Night", "colors": ["#123456", "#abcdef"]}]
    assert list_view.controls[6].content.controls[0].controls[0].controls[0].value == "Night"


def test_saved_palette_has_no_add_button(monkeypatch):
    monkeypatch.setattr(
        home, "load_palettes",
        lambda: [{"name": "Evening", "colors": ["#123456", "#abcdef"]}],
    )
    root = home.build(Palette(), SimpleNamespace(services=[]))
    saved_row = root.content.controls[6]
    details = saved_row.content.controls[0]
    swatches = details.controls[1]

    assert isinstance(swatches, home.ft.Row)
    assert not any(isinstance(control, home.ft.IconButton)
                   and control.icon == home.ft.Icons.ADD
                   for control in saved_row.content.controls[1:])


def test_current_palette_add_colors_button_navigates_to_color_wheel(monkeypatch):
    monkeypatch.setattr(home, "load_palettes", lambda: [])
    navigated = []
    root = home.build(
        Palette(colors=["#123456"]),
        SimpleNamespace(services=[]),
        navigate=navigated.append,
    )
    preview = root.content.controls[2]
    add_button = preview.controls[-1]

    assert add_button.content == "Add colors"
    add_button.on_click(None)
    assert navigated == ["Color Wheel"]


def test_home_has_no_separate_save_name_row(monkeypatch):
    monkeypatch.setattr(home, "load_palettes", lambda: [])
    root = home.build(Palette(), SimpleNamespace(services=[]))

    assert not any(isinstance(control, home.ft.TextField)
                   for control in root.content.controls)
    assert not any(isinstance(control, home.ft.FilledButton)
                   for control in root.content.controls)


def test_empty_palette_links_navigate_to_creation_pages(monkeypatch):
    monkeypatch.setattr(home, "load_palettes", lambda: [])
    navigated = []
    root = home.build(Palette(), SimpleNamespace(services=[]), navigate=navigated.append)
    preview = root.content.controls[2]
    links = preview.controls[0].content.spans

    links[1].on_click(None)
    links[3].on_click(None)
    preview.controls[1].on_click(None)

    assert navigated == ["Color Wheel", "Upload", "Color Wheel"]


def test_home_saved_list_scrolls_and_renders_all_palettes(monkeypatch):
    palettes = [
        {"name": f"Palette {index}", "colors": [f"#{index:06x}"]}
        for index in range(1, 9)
    ]
    monkeypatch.setattr(home, "load_palettes", lambda: palettes)

    root = home.build(Palette(), SimpleNamespace(services=[]))
    list_view = root.content
    assert list_view.scroll == home.ft.ScrollMode.AUTO
    assert list_view.tight is True
    assert list_view.expand is None
    assert list_view.controls[4].value == "Saved palettes (8)"
    saved_row_names = [
        list_view.controls[6 + index * 2].content.controls[0].controls[0].controls[0].value
        for index in range(8)
    ]
    assert saved_row_names == [f"Palette {index}" for index in range(1, 9)]