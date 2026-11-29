# Nocturne

Nocturne is a transparent, relaxing Herdr theme and layout for Linux, macOS, and Windows. Warm,
muted controls and translucent surfaces let your chosen images show through
while keeping terminals and agent activity readable. Choose a directory of
backgrounds, then use **Shuffle** in Herdr's top bar to change the scene.

![Nocturne](preview.png)

## What you see

- A full-window image, fitted with `cover`, behind the interface. The palette
  uses charcoal `#242321`, warm foreground `#eee9df`, and sand `#d6c6a8`.
  Terminal background opacity is `0.24`; padding is 14px horizontally and
  12px vertically. Keep the user's font preferences rather than requiring a font.
- A 272px left sidebar with a black `#00000088` surface. A 46px brand row
  holds Herdr, search, and the collapse control. Spaces and Agents share the
  remaining vertical room, with a 69px Settings/Add machine footer.
- A 42px top bar to the right with rounded tabs, new-tab control, **Shuffle**,
  and Files/Changes controls. Tabs are 29px tall with 7px corners and 12.8px text.
- The main terminal region has 10px outer padding and gaps. Split panes have
  12px corners, a 1px `#d2b87855` border, an accent focus border, 9px gaps,
  and a persistent 30px header, including when only one pane is open.
- Files or Changes opens to the right in a panel initially 368px wide,
  constrained to 280–900px, with 12px corners. A 28px status bar sits below.

## How it behaves

- Pick a random local JPG, JPEG, PNG, or WebP at layout startup and on
  **Shuffle**. Read subdirectories too. With random selection, the same image
  may be selected again. Copy the choice without converting its format and apply it immediately.
- The default image folder is `~/Pictures/backgrounds`. Both pickers read
  `nocturne-background.json` in Herdr's app home. Its `directory` is an
  absolute path. Running the standalone script with `HERDR_BACKGROUND_DIR`
  remembers a new folder after a successful copy. No restart is required.
- On missing images or failed copying, keep the current background and
  show an error notification. Shuffle must not silently claim success.
- Clicking a space selects it; right-click opens its menu; dragging reorders
  spaces. Group remote machines and nest Git worktrees beneath their checkout,
  showing branch and ahead/behind information where available.
- Agents can be sorted by priority or grouped by space. Priority sections are
  Needs you, Done, Working, and Idle. Working shows an animated spinner in
  `#b6c0c1`; blocked uses `#c7ad9f`; done uses `#b9bea5`; idle is subdued
  (`#817d75`). Pane headers also label blocked agents “Needs you”.
- Selecting tabs changes the active terminal. Double-click renames; right-click
  opens the menu; close removes a tab; dragging reorders; scrolling switches
  tabs. Keep the active tab scrolled into view. The + opens Herdr's new menu.
- Hovering a pane header reveals split-right, split-down, zoom, and close.
  Clicking the header focuses its pane. Files/Changes toggles the side panel,
  remembering its selection per space.
- Collapse reduces the sidebar to a rail (76px on macOS, preserving room for
  traffic lights); expand restores its previous width. Search opens the picker;
  Settings and Add machine use Herdr's standard dialogs.
- Keep Herdr's existing keys: `ctrl-shift-l` cycles layouts and `ctrl-shift-b`
  toggles the sidebar. No custom key bindings are bundled.

## Built from

- `layouts/nocturne.json`: root row, theme `nocturne`, image background;
  `sidebar` column (brand, spaces/agents, footer), `work` column (tabs,
  work-body with active terminal and hidden panel, status), and a 1px
  background-controller block. `layouts/nocturne.svg` is the settings preview.
- `themes/nocturne.json`: 16 ANSI colors, cursor/selection, and semantic UI
  colors. `preview.png` is the real screenshot for the gallery.
- `modern-chrome`: brand/header and `{footer: true}` role.
- `modern-spaces`: space and machine navigation, Git/worktree inspection.
- `modern-agents`: live status, grouping, pinning, and agent navigation order.
- `modern-tabs`: tabs, panel selection, new-menu, and Shuffle command.
- `modern-pane`: header for the pane passed through Herdr's pane props.
- `modern-background`: zero-size controller; guard startup work with
  `checking()`, listen to `nextCommand()`, and handle `modern-background.shuffle`.
  Use `appHome()`, `readTextFile()`, `exec()`, `run("layout.set", {layout})`,
  and `notify()` to select, convert, apply, and report errors.
- Shipped dependencies include `files`, `changes`, `workspace-status`,
  `new-menu`, `menu`, `picker`, `machine-add`, and `agents` for the sort popup.
  Icons reference shipped `workspace-chrome`, `pane`, `files`, `changes`,
  and `tabs` assets, plus `frame/welcome/herdr.png`. They are not bundled here.
- The mods use native `gpui-kit` and `gpui-base`, not HTML/CSS. Live data comes
  from `spaces()`, `machines()`, `agents()`, `terminals()`, `panes()`, `theme()`,
  `window()`, and `layout()`. Commands select/reorder spaces and tabs, focus/
  split/zoom/close panes, resize/show/hide layout nodes, and open overlays.
  Shared state, local storage, timers, and folder watches keep navigation current.
- Background selection runs the bundled Python script using only its standard library. Spaces
  runs Git inspection and `hc` machine commands, including machine reconnection
  when requested. There are no direct `fetch` calls in the bundled mods;
  remote machine operations use Herdr's existing connections.
- `scripts/rotate-background.py` uses Python 3, writes
  `backgrounds/nocturne-current.<original-extension>`, and remembers the chosen source folder.
  The optional launchd job runs it at login and every 900 seconds.

## Watch out

- Target Linux, macOS, and Windows with Python 3 and Herdr custom-layout/mod support.
  On Windows try `py -3`, `python`, then `python3`; elsewhere try `python3`, then `python`.
  Pass paths as process arguments and let Python handle drive letters and Unicode.
  Initial mod checks were verified with Herdr 0.1.18. Built-in asset paths and
  commands can change across versions; keep them in the dependency inventory.
- All background operations are local even while viewing a remote space.
  Mods read the selected directory and write Herdr's background cache. They
  run real programs; describe these capabilities when installing for someone.
- Use `HERDR_APP_HOME` consistently for an alternate app home. The app picker
  reads the persisted folder, not a one-off environment variable in your shell.
- Eight starter paintings are bundled under `mods/modern-background/images/`.
  On first application, `initialize.py` fills an empty `~/Pictures/backgrounds`
  and saves the directory, preserving existing images and configured folders.
  After initialization users can replace or delete the images freely.
  See `ARTWORKS.md` for credits. If users later empty the folder, add images first.
  Each in-app shuffle creates a uniquely named image; old cache images are not
  automatically removed. The optional scheduler updates the fixed image, while
  Shuffle applies a uniquely named one; scheduling does not guarantee live rotation
  after Shuffle has changed the active background path.
- Install alongside existing layouts. If a `modern-*` name is already taken,
  rename the incoming mod and all its references rather than overwriting it.
  The controller's layout path and Shuffle command must follow any renaming.
- The recipe describes the packaged files. Preserve upstream Apache-2.0
  licensing and modification notices for adapted mods; see `NOTICE`.
- Replace the launchd file's checkout-path placeholder before installing it.
  Layout switching is not part of the scheduled script.

## Done when

1. Copy the layout JSON/SVG, theme JSON, and all six mod folders into their
   matching folders under `~/.config/herdr-app`, preserving existing names.
2. Run `python3 mods/modern-background/initialize.py` to install the starter
   images, or run
   `HERDR_BACKGROUND_DIR="$HOME/Pictures/landscapes" ./scripts/rotate-background.sh`
   to select and remember another folder. Confirm an image and config are written.
3. `herdr-app check` passes for each included mod. Switch with
   `herdr-app do layout.switch '{"name":"nocturne"}'` and inspect the window.
4. Shuffle uses the remembered folder and changes the active background path
   to `backgrounds/nocturne-<id>.<original-extension>`. A missing/empty folder shows an
   error and leaves the current background intact.
5. Tabs, pane hover controls, sidebar collapse, agent sorting/status, and
   Files/Changes work. Changing spaces restores each space's panel selection.
6. Restart Herdr and verify the selected folder still works. Users can return
   to their existing layout with the layout switcher.
