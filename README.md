# Color Theory App

A desktop and web app for building color palettes that look good **and** are readable for everyone. You can pull colors from a photo, make color-wheel harmonies, see how colors change on different backgrounds and under different lighting, and check a palette against WCAG contrast rules and simulated color blindness.

## Why

Picking colors is hard. A palette can look great to the person who made it and still be unreadable for someone with low vision or color blindness. Most tools handle either color theory or accessibility, not both. This app puts them in one place, you build a palette, learn why it works, and check that everyone can read it.

## Features

- **Get a palette from a photo:** upload an image to get its most common colors and how much of the image each one covers, or click anywhere on the image to pick a color.
- **Color wheel harmonies:** complementary, split-complementary, triadic, tetradic, analogous, and monochromatic palettes from any base color.
- **Color theory sandbox:** see simultaneous contrast, find matching colors, and preview glow, colored light and shadow, and relighting.
- **Accessibility checker**
  - WCAG 2.x contrast ratios, with AA/AAA pass/fail for normal text, large text, and UI elements
  - Previews under protan\[opia/omaly\], deuteran\[opia/omaly\], tritan\[opia/omaly\], achromatopsia, cataracts, low contrast sensitivity, and blur, each with adjustable severity
- **Saved palettes:** palettes are kept between sessions and can be exported from the Home page.
- **Built-in explanations:** each tool explains the color theory or accessibility idea behind it.
- **Persistant Palette:** collapsable, sidebar palette accessible from every page.


**Stack:** Python 3.10+, [Flet](https://flet.dev), NumPy, SciPy, Pillow, pytest

## App Demo

### Video Demo
<p align="center">
  <video src="[https://github.com/user-attachments/assets/802fd49b-503a-43e2-8974-a0aa7de7ec7d](https://github.com/user-attachments/assets/58e62034-ea0f-4691-afa1-6816f2b8fcfd)" width="80%" height="100%" controls></video>
</p>

### App Screenshots

Home Page - landing page and palette library
<p align="center">
  <img src="images\home_page.png" alt="Screenshot of app home page" width="800">
</p>

Image Upload Page - upload an image to extract colors for a palette
<p align="center">
  <img src="images\image_upload_sample.png" alt="Screenshot of app image upload page in sampling mode" width="800">
</p>
<p align="center">
  <img src="images\image_upload_extract.png" alt="Screenshot of app image upload page in extraction mode" width="800">
</p>

Color Wheel Page - using color harmonies, manually build a palette one-by-one or generate a whole palette
<p align="center">
  <img src="images\color_wheel_manual.png" alt="Screenshot of app color wheel page in manual mode" width="800">
</p>
<p align="center">
  <img src="images\color_wheel_generate.png" alt="Screenshot of app color wheel page in generate mode" width="800">
</p>

Sandbox Page - explore how your palette appears in different situations
<p align="center">
  <img src="images\sandbox_surround.png" alt="Screenshot of app sandbox page in surround mode" width="800">
</p>
<p align="center">
  <img src="images\sandbox_match.png" alt="Screenshot of app sandbox page in match mode" width="800">
</p>
<p align="center">
  <img src="images\sandbox_glow.png" alt="Screenshot of app sandbox page in glow mode" width="800">
</p>
<p align="center">
  <img src="images\sandbox_light_shadow.png" alt="Screenshot of app sandbox page in light & shadow mode" width="800">
</p>
<p align="center">
  <img src="images\sandbox_relight.png" alt="Screenshot of app sandbox page in relight mode" width="800">
</p>

Accessibility Page - check color contrast and run vision impairment simulations
<p align="center">
  <img src="images\accessibility_contrast.png" alt="Screenshot of app accessibility page in contrast tab" width="800">
</p>
<p align="center">
  <img src="images\accessibility_vision_1.png" alt="Screenshot of app accessibility page in vision tab with color blindness simulation" width="800">
</p>
<p align="center">
  <img src="images\accessibility_vision_2.png" alt="Screenshot of app accessibility page in vision tab with color blindness and low contrast vision simulation" width="800">
</p>

clicking a color swatch from the color palette for color details
<p align="center">
  <img src="images\color_details.png" alt="Screenshot of app when a swatch on the color palette is clicked on" width="800">
</p>

## Getting started

```bash
git clone https://github.com/angelml1/-Color_Theory_App.git
cd -- -Color_Theory_App
pip install -r requirements.txt
python main.py
```

Run the tests:

```bash
pytest
```

## Project structure

```
main.py         app entry point and navigation
pages/          one module per screen (home, upload, color wheel, sandbox, accessibility)
components/     reusable UI pieces (swatches, color wheel, pickers, previews)
color_math/     color math for accessibility and sandbox simulations, contrast checking, and converting between color formats
education/      explanation text shown in the app
tests/          pytest suite
images/			images used for README.md
```

## Team

Built as a team project for a Human-Centered Computing course.

- **Angel Martinez:** image upload page
- **Jade Collins:** color wheel page, accessibility page, persistant palette
- **Shabhan George:** Home page and navigation
- **Cori Allen:** color theory sandbox page (surround, match, glow, lighting), educational text

## Future Roadmap

- Suggest the closest accessible color when a contrast check fails
- Save and share palettes by URL in the web version
