# Nocturne

![Nocturne](preview.png)

Nocturne is a warm, photo-backed Herdr layout inspired by old paintings,
candlelit rooms, and quiet evening work. It combines a translucent sidebar,
rounded terminal panes, muted ochre controls, agent status sections, and
rotating backgrounds.

## Install

Nocturne requires Herdr with support for custom layouts and mods on macOS.

```sh
mkdir -p ~/.config/herdr-app/layouts ~/.config/herdr-app/themes
cp layouts/nocturne.json layouts/nocturne.svg ~/.config/herdr-app/layouts/
cp themes/nocturne.json ~/.config/herdr-app/themes/
cp -R mods/* ~/.config/herdr-app/mods/
```

Add your own `.jpg`, `.jpeg`, `.png`, or `.webp` images to
`~/Pictures/backgrounds`, then select the layout:

```sh
./scripts/rotate-background.sh
herdr-app do layout.switch '{"name":"nocturne"}'
```

No personal images are included. The Shuffle button selects and converts a
background from your local image directory.

## Included

- `layouts/nocturne.json` and `layouts/nocturne.svg`
- `themes/nocturne.json`
- `mods/` for the sidebar, tabs, panes, agents, spaces, and background shuffle
- `scripts/rotate-background.sh`

The optional launchd file requires replacing its placeholder paths with the
local checkout path before installing it.
