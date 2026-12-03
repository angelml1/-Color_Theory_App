# main functionality
import flet as ft

from components.layout import build_shell
from palette_state import Palette
from pages import accessibility, color_wheel, home, upload, color_theory


def main(page: ft.Page):
    page.title = "Color Theory App"
    page.theme_mode = ft.ThemeMode.LIGHT
    palette = Palette()
    build_shell(page, palette, {
        "Home": lambda active_palette, navigate=None: home.build(
            active_palette, page, navigate=navigate),
        "Color Wheel": color_wheel.build,
        "Upload": lambda palette: upload.build(page, palette),
        "Sandbox": color_theory.build,
        "Accessibility": accessibility.build,  
    })


ft.run(main)