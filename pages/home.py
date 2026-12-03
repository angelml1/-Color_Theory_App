import io
import re

import flet as ft
from PIL import Image, ImageDraw, ImageFont

from components.swatch import swatch
from palette_library import load_palettes, save_palettes, subscribe_palettes
from palette_state import MAX_COLORS


def palette_jpeg(name: str, colors: list[str]) -> bytes:
    margin = 24
    swatch_width = 140
    swatch_height = 150
    gap = 12
    width = max(520, margin * 2 + len(colors) * swatch_width
                + max(len(colors) - 1, 0) * gap)
    image = Image.new("RGB", (width, 260), "white")
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.load_default(size=24)
    label_font = ImageFont.load_default(size=16)
    draw.text((margin, 22), name, fill="#222222", font=title_font)

    for index, color in enumerate(colors):
        x = margin + index * (swatch_width + gap)
        draw.rounded_rectangle(
            (x, 64, x + swatch_width, 64 + swatch_height),
            radius=10,
            fill=color,
        )
        label = color.upper()
        label_width = draw.textlength(label, font=label_font)
        draw.text(
            (x + (swatch_width - label_width) / 2, 224),
            label,
            fill="#333333",
            font=label_font,
        )

    output = io.BytesIO()
    image.save(output, format="JPEG", quality=92, optimize=True)
    return output.getvalue()


def build(palette, page: ft.Page, navigate=None) -> ft.Control:
    saved_palettes = load_palettes()
    picker = ft.FilePicker()
    page.services.append(picker)

    status = ft.Text(size=12, color=ft.Colors.GREY_700)
    current_count = ft.Text(size=12, color=ft.Colors.GREY_700)
    saved_empty = ft.Text("No palettes saved yet.", italic=True)
    saved_title = ft.Text(size=18, weight=ft.FontWeight.BOLD)

    def toggle_theme(e):
        page.theme_mode = (ft.ThemeMode.DARK if e.control.value
                           else ft.ThemeMode.LIGHT)
        page.update()

    theme_switch = ft.Switch(
        label="Dark mode",
        value=getattr(page, "theme_mode", None) == ft.ThemeMode.DARK,
        on_change=toggle_theme,
    )
    root = None
    list_view = None

    def set_status(message: str):
        status.value = message
        try:
            status.update()
        except Exception:
            pass

    def render():
        colors = list(palette.colors)
        current_count.value = f"{len(colors)} of {MAX_COLORS} colors"
        saved_title.value = f"Saved palettes ({len(saved_palettes)})"
        saved_empty.visible = not saved_palettes
        if root is not None:
            list_view.controls = [
                ft.Row(
                    [ft.Text("Home", size=22, weight=ft.FontWeight.BOLD), theme_switch],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Row(
                    [
                        ft.Text("Current palette", size=18, weight=ft.FontWeight.BOLD),
                        current_count,
                        ft.TextButton("Clear", on_click=lambda e: palette.set([])),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                build_current_palette_preview(colors),
                ft.Divider(height=1),
                saved_title,
                saved_empty,
                *build_saved_rows(),
                status,
            ]
            try:
                root.update()
            except Exception:
                pass

    def rename_saved(index: int, name: str):
        name = name.strip()
        if not name or name == saved_palettes[index]["name"]:
            render()
            return
        old_name = saved_palettes[index]["name"]
        saved_palettes[index]["name"] = name
        try:
            save_palettes(saved_palettes)
        except OSError:
            saved_palettes[index]["name"] = old_name
            set_status("Couldn't save the renamed palette to disk.")
            return
        set_status(f"Renamed palette to {name}.")
        render()

    def on_saved_palettes_changed(items):
        saved_palettes[:] = items
        render()

    def use_saved(item):
        palette.set(item["colors"])
        set_status(f"Loaded {item['name']} into the current palette.")

    def delete_saved(index: int):
        deleted = saved_palettes.pop(index)
        try:
            save_palettes(saved_palettes)
        except OSError:
            saved_palettes.insert(index, deleted)
            set_status("Couldn't save palette changes to disk.")
            render()
            return
        set_status(f"Deleted {deleted['name']}.")

    def build_saved_rows():
        rows = []
        for index, item in enumerate(saved_palettes):
            name_text = ft.Text(item["name"], weight=ft.FontWeight.W_500)
            name_field = ft.TextField(
                value=item["name"], dense=True, width=240, max_length=40,
                visible=False,
            )
            rename_button = ft.IconButton(
                icon=ft.Icons.EDIT_OUTLINED,
                tooltip="Rename palette",
                icon_size=16,
            )
            save_name_button = ft.IconButton(
                icon=ft.Icons.CHECK,
                tooltip="Save name",
                icon_size=16,
                visible=False,
            )

            def start_rename(e, name_text=name_text, name_field=name_field,
                             rename_button=rename_button,
                             save_name_button=save_name_button):
                name_text.visible = False
                rename_button.visible = False
                name_field.visible = True
                save_name_button.visible = True
                try:
                    root.update()
                except Exception:
                    pass

            def finish_rename(e, index=index, name_field=name_field):
                rename_saved(index, name_field.value or "")

            def export_handler(item=item):
                 async def on_click(e):
                     await export_saved(item)
                 return on_click

            rename_button.on_click = start_rename
            save_name_button.on_click = finish_rename
            name_field.on_submit = finish_rename

            swatches = ft.Row(
                [
                    ft.Container(
                        width=18, height=18, bgcolor=color,
                        border=ft.Border.all(1, ft.Colors.BLACK_12),
                        tooltip=color,
                    )
                    for color in item["colors"]
                ],
                spacing=3,
            )
            rows.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Row(
                                        [
                                            name_text,
                                            rename_button,
                                            name_field,
                                            save_name_button,
                                        ],
                                        spacing=2,
                                        tight=True,
                                    ),
                                    swatches,
                                    ft.Text(f"List of {len(item['colors'])} colors", size=11,
                                            color=ft.Colors.GREY_700),
                                ],
                                spacing=3,
                                expand=True,
                            ),
                            ft.TextButton(
                                "Replace",
                                icon=ft.Icons.SWAP_HORIZ,
                                tooltip="Replace current palette with this palette",
                                on_click=lambda e, item=item: use_saved(item),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DOWNLOAD,
                                tooltip="Download palette as JPG",
                                on_click=export_handler(),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                tooltip="Delete palette",
                                on_click=lambda e, index=index: delete_saved(index),
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=4,
                    ),
                    padding=ft.Padding.symmetric(vertical=7, horizontal=8),
                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                    border_radius=4,
                )
            )
            if index < len(saved_palettes) - 1:
                rows.append(ft.Divider(height=1))
        return rows

    def build_current_palette_preview(colors: list[str]) -> ft.Control:
        if not colors:
            preview = ft.Container(
                content=ft.Text(
                    spans=[
                        ft.TextSpan("Your palette is empty. Add colors from "),
                        ft.TextSpan(
                            "Color Wheel",
                            style=ft.TextStyle(
                                color=ft.Colors.PRIMARY,
                                decoration=ft.TextDecoration.UNDERLINE,
                            ),
                            on_click=lambda e: navigate("Color Wheel")
                            if navigate else None,
                        ),
                        ft.TextSpan(" or "),
                        ft.TextSpan(
                            "Upload",
                            style=ft.TextStyle(
                                color=ft.Colors.PRIMARY,
                                decoration=ft.TextDecoration.UNDERLINE,
                            ),
                            on_click=lambda e: navigate("Upload")
                            if navigate else None,
                        ),
                        ft.TextSpan("."),
                    ],
                    italic=True,
                ),
                height=24,
                alignment=ft.Alignment(-1, 0),
            )
            return ft.Row(
                [preview, build_add_colors_button()],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                wrap=True,
            )

        return ft.Row(
            [
                swatch(
                    color,
                    size=44,
                    on_click=lambda e, color=color: palette.remove(color),
                )
                for color in colors
            ] + [build_add_colors_button()],
            spacing=6,
            wrap=True,
        )

    def build_add_colors_button() -> ft.Control:
        return ft.TextButton(
            "Add colors",
            icon=ft.Icons.ADD,
            tooltip="Open Color Wheel to add colors",
            on_click=lambda e: navigate("Color Wheel") if navigate else None,
        )

    async def export_saved(item):
        safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", item["name"]).strip("._")
        safe_name = safe_name or "palette"
        content = palette_jpeg(item["name"], item["colors"])
        try:
            destination = await picker.save_file(
                dialog_title="Download palette as JPG",
                file_name=f"{safe_name}.jpg",
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["jpg", "jpeg"],
                src_bytes=content,
            )
        except Exception:
            set_status(f"Couldn't download {item['name']} as JPG.")
            return
        if destination:
            set_status(f"Downloaded {item['name']} as JPG.")

    palette.subscribe(render)
    list_view = ft.Column(
        controls=[],
        spacing=12,
        tight=True,
        scroll=ft.ScrollMode.AUTO,
    )
    root = ft.Container(
        content=list_view,
        expand=True,
    )
    subscribe_palettes(on_saved_palettes_changed)
    render()
    return root