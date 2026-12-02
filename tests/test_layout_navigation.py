import asyncio
from types import SimpleNamespace

import flet as ft

from components.layout import build_shell
from palette_state import Palette


def test_create_menu_switches_to_color_wheel_and_upload():
    page = SimpleNamespace(controls=[], overlay=[], width=924,
                           add=lambda control: page.controls.append(control),
                           update=lambda: None)
    pages = {
        "Home": lambda palette, navigate=None: ft.Text("Home"),
        "Color Wheel": lambda palette: ft.Text("Wheel"),
        "Upload": lambda palette: ft.Text("Upload"),
        "Sandbox": lambda palette: ft.Text("Sandbox"),
    }
    build_shell(page, Palette(), pages)

    shell = page.controls[0]
    nav = shell.content.controls[0]
    create_slot = nav.content.controls[1]
    create_button = create_slot.content
    create_menu = page.overlay[0]
    content = shell.content.controls[2].content.controls[0]

    assert create_button.content.controls[0].value == "Create"
    assert create_button.content.controls[1].icon.name == "ARROW_DROP_DOWN"
    menu_items = create_menu.content.content.controls
    assert [item.content.value for item in menu_items] == [
        "Color Wheel", "Image Upload",
    ]
    assert create_menu.left == 0 and create_menu.top == 0
    assert create_menu.visible is False
    assert all(slot.expand is True for slot in nav.content.controls)
    assert create_slot.height == 44

    event = lambda data: SimpleNamespace(data=data)
    asyncio.run(create_slot.on_hover(event("true")))
    assert create_menu.visible is True
    assert create_menu.left == 385 and create_menu.top == 56
    asyncio.run(create_menu.on_hover(event("true")))
    asyncio.run(create_slot.on_hover(event("false")))
    assert create_menu.visible is True
    asyncio.run(create_menu.on_hover(event("false")))
    assert create_menu.visible is False
    asyncio.run(create_slot.on_hover(event("true")))
    menu_items[0].on_click(None)
    assert content.content.value == "Wheel"
    assert create_menu.visible is False
    asyncio.run(create_slot.on_hover(event("true")))
    assert create_menu.visible is True
    menu_items[1].on_click(None)
    assert content.content.value == "Upload"
    assert create_menu.visible is False
