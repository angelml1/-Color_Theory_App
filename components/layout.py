# page layout (header, etc)
import asyncio

import flet as ft

from components.palette import palette_sidebar

PAGE_HINTS = {
    "Home": "Saved palettes, your current palette and the theme toggle",
    "Color Wheel": "Pick a color and explore harmonies",
    "Upload": "Extract colors from an image",
    "Sandbox": "Experiment with color theory: surround, glow, shadow and relight",
    "Accessibility": "Check contrast and simulate color vision conditions",
}


def build_shell(page: ft.Page, palette, pages: dict):
    """pages: {"Home": home.build, ...}, each build(palette) -> ft.Control."""
    cache = {}
    content = ft.Container(expand=True, padding=16)
    nav_buttons = {}
    create_pages = ("Color Wheel", "Upload")
    create_menu = None
    create_button = None
    create_slot = None
    create_hovered = False
    menu_hovered = False

    async def close_menu_if_pointer_left():
        await asyncio.sleep(0.12)
        if not create_hovered and not menu_hovered:
            create_menu.visible = False
            page.update()

    async def on_menu_hover(e):
        nonlocal menu_hovered
        menu_hovered = str(e.data).lower() == "true"
        if not menu_hovered and not create_hovered:
            await close_menu_if_pointer_left()

    async def on_create_hover(e):
        nonlocal create_hovered
        create_hovered = str(e.data).lower() == "true"
        if create_hovered:
            slot_width = (page.width / max(len(nav_controls), 1)
                          if page.width else 0)
            slot_index = nav_controls.index(create_slot)
            menu_left = 8 + slot_index * slot_width + (slot_width - 170) / 2
            if page.width:
                menu_left = max(0, min(menu_left, page.width - 170))
            create_menu.left = menu_left
            create_menu.top = 56
            create_menu.visible = True
            page.update()
        else:
            await close_menu_if_pointer_left()

    def show(name: str):
        # leaving a page ends any eyedropper session
        palette.pick.cancel()
        if create_menu is not None:
            create_menu.visible = False
        if name not in cache:
            if name == "Home":
                cache[name] = pages[name](palette, navigate=show)
            else:
                cache[name] = pages[name](palette)
        content.content = cache[name]
        for n, b in nav_buttons.items():
            b.style = ft.ButtonStyle(
                color=ft.Colors.ON_INVERSE_SURFACE,
                bgcolor=(ft.Colors.with_opacity(0.2, ft.Colors.ON_INVERSE_SURFACE)
                         if n == name or (n == "Create" and name in create_pages)
                         else None))
        if create_button is not None:
            create_button.style = ft.ButtonStyle(
                color=ft.Colors.ON_INVERSE_SURFACE,
                bgcolor=(ft.Colors.with_opacity(0.2, ft.Colors.ON_INVERSE_SURFACE)
                         if name in create_pages else None),
            )
        page.update()

    create_menu_added = False
    nav_controls = []
    for name in pages:
        if name in create_pages:
            if not create_menu_added:
                create_button = ft.TextButton(
                    content=ft.Row(
                        [
                            ft.Text("Create", color=ft.Colors.ON_INVERSE_SURFACE),
                            ft.Icon(ft.Icons.ARROW_DROP_DOWN,
                                    color=ft.Colors.ON_INVERSE_SURFACE, size=20),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=2,
                        tight=True,
                    ),
                    tooltip="Create a palette using the Color Wheel or an image",
                    expand=True,
                )
                menu_items = [
                    ft.TextButton(
                        ft.Text(
                            "Image Upload" if option == "Upload" else option,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        width=160,
                        on_click=lambda e, n=option: show(n),
                    )
                    for option in create_pages
                ]
                create_menu = ft.Container(
                    content=ft.Container(
                        content=ft.Column(
                            menu_items,
                            spacing=0,
                            tight=True,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        width=170,
                        padding=4,
                        bgcolor=ft.Colors.SURFACE_CONTAINER,
                        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                        border_radius=4,
                    ),
                    left=0,
                    top=0,
                    height=96,
                    width=170,
                    on_hover=on_menu_hover,
                    visible=False,
                )
                create_slot = ft.Container(
                    content=create_button,
                    expand=True,
                    height=44,
                    on_hover=on_create_hover,
                )
                page.overlay.append(create_menu)
                nav_controls.append(create_slot)
                create_menu_added = True
            continue
        button = ft.TextButton(
            name,
            tooltip=PAGE_HINTS.get(name),
            on_click=lambda e, n=name: show(n),
            expand=True,
        )
        nav_buttons[name] = button
        nav_controls.append(
            ft.Container(content=button, expand=True, alignment=ft.Alignment(0, 0))
        )

    nav = ft.Container(
        ft.Row(nav_controls, spacing=0, expand=True),
        padding=8,
        bgcolor=ft.Colors.INVERSE_SURFACE,
    )
    body = ft.Container(
        content=ft.Row(
            [content, palette_sidebar(palette)],
            expand=True,
            # STRETCH keeps the palette sidebar full height (color-wheel branch)
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        expand=True,
    )

    page.add(
        ft.Container(
            content=ft.Column(
                [nav, ft.Divider(height=1), body],
                expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            expand=True,
        )
    )
    show(next(iter(pages)))