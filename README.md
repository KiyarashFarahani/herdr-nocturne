# Herdr Nocturne

Nocturne is a transparent, relaxing Herdr layout for Linux, macOS, and Windows.
It combines a translucent sidebar, rounded terminal panes, warm controls, agent
status sections, and eight starter paintings. Use **Shuffle** in the top bar
to change backgrounds, or replace the paintings with your own images.

![Nocturne preview](preview.png)

## Requirements

- Herdr app with support for custom layouts and mods
- Python 3 available to Herdr as `python3`, `python`, or `py -3` (Windows)

Supported source formats are `.jpg`, `.jpeg`, `.png`, and `.webp`.

## Install

Install Herdr and Python 3, then open a terminal in this checkout. If you
already have mods named `modern-*`, back them up or rename the incoming mods
and their references before copying.

On Linux or macOS:

```sh
app_dir="${HERDR_APP_HOME:-$HOME/.config/herdr-app}"
mkdir -p "$app_dir/layouts" "$app_dir/themes" "$app_dir/mods"
cp layouts/nocturne.json layouts/nocturne.svg "$app_dir/layouts/"
cp themes/nocturne.json "$app_dir/themes/"
cp -R mods/* "$app_dir/mods/"
```

Install the starter images, pick an initial background, and switch to the layout:

```sh
python3 mods/modern-background/initialize.py
./scripts/rotate-background.sh
herdr-app do layout.switch '{"name":"nocturne"}'
```

On Windows, use PowerShell from the checkout (install Python 3 first):

```powershell
$appHome = if ($env:HERDR_APP_HOME) { $env:HERDR_APP_HOME } else { "$HOME/.config/herdr-app" }
New-Item -ItemType Directory -Force "$appHome/layouts", "$appHome/themes", "$appHome/mods" | Out-Null
Copy-Item layouts/nocturne.json, layouts/nocturne.svg "$appHome/layouts/"
Copy-Item themes/nocturne.json "$appHome/themes/"
Copy-Item mods/* "$appHome/mods/" -Recurse
py -3 mods/modern-background/initialize.py $appHome
py -3 scripts/rotate-background.py $appHome
herdr-app do layout.switch --name nocturne
```

Use `python` instead of `py -3` if your Python installation has no launcher.
The default image folder on Windows is `$HOME/Pictures/backgrounds`.
To choose another folder, set `$env:HERDR_BACKGROUND_DIR = "D:/My Pictures"`
and run `py -3 scripts/rotate-background.py` again. In the JSON configuration,
use forward slashes (`D:/My Pictures`) or escaped backslashes.
Keep the complete `modern-background` folder, including its Python script and images.

The layout and mods hot-reload while Herdr is running. `HERDR_APP_HOME`
selects an alternate Herdr configuration directory; the commands above respect it.
To validate a mod on Linux or macOS:

```sh
herdr-app check "$app_dir/mods/modern-background"
herdr-app check "$app_dir/mods/modern-tabs"
```

On Windows, use `herdr-app check "$appHome/mods/modern-background"`.

## Backgrounds

Eight starter paintings are bundled in `mods/modern-background/images/`.
On first application, Nocturne copies them to `~/Pictures/backgrounds` if that
folder has no supported images and no background folder has been configured.
Existing images and saved folder preferences are preserved. Later applications
leave the folder alone, so you can add, replace, or delete images there freely.
The initializer above performs the same setup for manual installation.
See [ARTWORKS.md](ARTWORKS.md) for painting credits and public-domain sources.

The portable script (`python3 scripts/rotate-background.py`, or `py -3` on
Windows) chooses a random image and writes it with its original extension:

```text
~/.config/herdr-app/backgrounds/nocturne-current.<jpg|jpeg|png|webp>
```

Choose another source directory (the script remembers it for Shuffle and future runs):

```sh
HERDR_BACKGROUND_DIR="$HOME/Pictures/landscapes" \
  ./scripts/rotate-background.sh
```

The selected folder is stored in `~/.config/herdr-app/nocturne-background.json`:

```json
{ "directory": "/absolute/path/to/your/images" }
```

Both the script and the app read this file. Without it they use
`~/Pictures/backgrounds`. You can edit the file directly; use an absolute path.
`HERDR_BACKGROUND_DIR` overrides the saved folder for the script and saves the
new choice after a successful copy. You do not need to restart Herdr.
Missing folders, empty folders, and copy failures show an in-app error.

The in-app **Shuffle** button copies a randomly chosen image without converting
its format. It creates a uniquely named image under `~/.config/herdr-app/backgrounds/`, then applies the
new layout immediately.

The same process can be tested without the button:

```sh
herdr-app do modern-background.shuffle
```

`{"ok":true}` means Herdr accepted the command. The active layout should also
show a new `backgrounds/nocturne-<id>.<original-extension>` image path.

## Optional automatic rotation (macOS)

`com.kiyarash.herdr-nocturne.plist` is an optional macOS `launchd` job that
runs the script at login and every 15 minutes. This updates the fixed
`nocturne-current` file; it does not switch the active layout or replace the
uniquely named image applied by Shuffle. Use Shuffle for immediate changes.
The scheduler is optional and macOS-only. Replace its placeholder paths
with the checkout path before installing it:

```sh
cp com.kiyarash.herdr-nocturne.plist \
  ~/Library/LaunchAgents/com.kiyarash.herdr-nocturne.plist
launchctl bootstrap "gui/$(id -u)" \
  ~/Library/LaunchAgents/com.kiyarash.herdr-nocturne.plist
```

To stop it:

```sh
launchctl bootout "gui/$(id -u)/com.kiyarash.herdr-nocturne"
```

## Included parts

- `layouts/nocturne.json` — window structure, pane framing, sidebar,
  panels, colors, and background reference.
- `layouts/nocturne.svg` — layout preview.
- `themes/nocturne.json` — warm dusk terminal and UI colors.
- `mods/modern-background` — installs starter images, copies backgrounds, handles the
  `modern-background.shuffle` command, and applies the active layout.
- `mods/modern-tabs` — custom tab bar, panel controls, tab scrolling, and the
  **Shuffle** button.
- `mods/modern-spaces` — space sidebar with Git/worktree information.
- `mods/modern-agents` — agent grouping, status sections, and sorting.
- `mods/modern-chrome` — title bar, search, sidebar toggle, settings, and
  machine controls.
- `mods/modern-pane` — terminal pane headers and pane actions.
- `scripts/rotate-background.py` — portable standalone background picker.
- `scripts/rotate-background.sh` — Linux/macOS wrapper for the Python picker.
- `com.kiyarash.herdr-nocturne.plist` — optional macOS scheduler.

## Sharing

The eight starter paintings are the only bundled background images. Additions
to your personal `~/Pictures/backgrounds` folder are not automatically included
in this repository. Painting credits and source records are in `ARTWORKS.md`.

For Herdr’s public layout catalog, publish the repository with the GitHub
topic:

```text
herdr-layout
```

The SVG preview is used in local Herdr settings; `preview.png` is the
screenshot used by the catalog.

## License

Original Nocturne contributions use the MIT License in `LICENSE`. The five
adapted Herdr interface mods retain Apache-2.0; see `NOTICE` and
`licenses/Herdr-Apache-2.0.txt` for their origins and license. The preview uses
the bundled Thomas Cole painting; its exact source is recorded in
`ARTWORKS.md` and `ARTWORKS.sources.json`.

## Verification

```sh
python3 tests/test_background.py
node tests/background-mod.mjs
herdr-app check mods/modern-background
```

On Windows, run `py -3 tests/test_background.py` and the same Node command.
Node.js is needed only for the JavaScript checks, not for using the theme.

The Python checks exercise installation and image copying in temporary folders.
The JavaScript checks cover macOS/Linux/Windows launcher selection and errors
with mocked Herdr APIs. GitHub Actions runs both checks on all three OSes.
These checks do not replace a visual Herdr smoke test on each desktop.
