# The Devil’s Fonts

An open-source font collection for [The Devil’s Toys](https://github.com/tpskowski/the-devils-toys). **All fonts in this repository are AI-generated.**

## Mara Voss

A clean companion face with solid strokes, taller small caps, and roomier spacing for small labels. [Desktop TTF](mara-voss/MaraVoss-Regular.ttf) · [Web WOFF2](mara-voss/MaraVoss-Regular.woff2)

![Mara Voss alphabet and small-size samples](mara-voss/MaraVoss-specimen.png)

## Mara Voss Distressed

A textured display face best at larger sizes. Download the [TTF](mara-voss-distressed/MaraVossDistressed-Regular.ttf) for desktop use or the [WOFF2](mara-voss-distressed/MaraVossDistressed-Regular.woff2) for the web.

![Mara Voss Distressed specimen showing the alphabet, numerals, and accented letters](mara-voss-distressed/MaraVossDistressed-specimen.png)

## Mara Voss Distressed Text

A cut for small labels. Its capitals echo the arched shoulders of the original M and the hooked strokes of the V. The taller small caps keep the display face’s character widths and ink texture. The monochrome outlines retain a few larger chips in each letter. [Desktop TTF](mara-voss-distressed-text/MaraVossDistressedText-Regular.ttf) · [Web WOFF2](mara-voss-distressed-text/MaraVossDistressedText-Regular.woff2)

![Display and text cuts compared at small sizes in layered ink and monochrome](mara-voss-distressed-text/MaraVossDistressedText-specimen.png)

[View the capital alphabet](mara-voss-distressed-text/MaraVossDistressedText-capitals.png) · [Compare the M and V outlines with v0.92](mara-voss-distressed-text/MaraVossDistressedText-MV-v0.93.png)

[See Lorem ipsum at 9, 12, 18, and 24 pt](mara-voss-distressed-text/MaraVossDistressedText-Lorem-ipsum-v0.93.png).

To rebuild a font, install the dependencies with `python -m pip install fonttools brotli pillow`, then run the command for its family.

| Family | Build command |
| --- | --- |
| Mara Voss | `python mara-voss/build.py` |
| Mara Voss Distressed | `python mara-voss-distressed/build.py` |
| Mara Voss Distressed Text | `python mara-voss-distressed/build.py --text` |

## Versions and build downloads

Each family has its own `VERSION` file and Git tags of the form `<family>-v<version>`. Mara Voss and Mara Voss Distressed use `0.90`. Mara Voss Distressed Text uses `0.93`.

For application builds, download the tagged WOFF2 or TTF at build time and serve it with the application. Once the tags are published on GitHub, this URL pattern serves the checked-in binary directly:

```text
https://raw.githubusercontent.com/<owner>/<repo>/<tag>/<family>/<filename>
```

For example, the Mara Voss web font uses `mara-voss-v0.90/mara-voss/MaraVoss-Regular.woff2` after the repository name. To roll back, use the earlier tag. A full commit SHA also works as an exact pin.

To release a family, increase its version by 0.01 for a compatible update or advance to the next whole number for changes that can break layouts. Rebuild and commit its fonts together with its source and version file. Tag that commit and push the new tag alongside the branch. For example, after preparing Mara Voss 0.91:

```sh
git tag -a mara-voss-v0.91 -m "Mara Voss 0.91"
git push origin main refs/tags/mara-voss-v0.91
```

Keep published tags in place so earlier builds can continue fetching their pinned versions.

## Licensing

To the extent the project holds copyright or related rights in the fonts, glyph outlines, specimens, and ink reference artwork, it dedicates them to the public domain under [CC0 1.0 Universal](LICENSE-CC0). You may use, embed, modify, and redistribute these assets commercially or otherwise. Attribution is welcome and optional.

The Python build code is available under the [MIT License](LICENSE-MIT). The glyph outlines embedded in the scripts are covered by the CC0 dedication.
