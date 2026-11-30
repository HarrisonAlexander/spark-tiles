# Spark Tiles — Omarchy-style tiling for GNOME on the DGX Spark (Forge)

Built 2026-11-28 on the Spark (formerly "Omarchy tiling", renamed 2026-11-30). Gives GNOME the tiling behaviour of
[Omarchy](https://github.com/basecamp/omarchy), switched on and off from the
command line. **It never starts by itself.**

## What Omarchy's tiling is

Omarchy runs on **Hyprland**. Its default layout is Hyprland's **dwindle**
layout (Omarchy's menus just call it "tiling"): each new window splits the
focused one in half, along its longer side. Two more layouts, cycled per
workspace with `SUPER+L`: **scrolling** (a sideways strip of columns) and
**floating** (Omarchy's own addition). See `omarchy-reference/`.

## Why Forge, not Hyprland

- Ubuntu 24.04 doesn't package Hyprland. Omarchy's config is Lua for a very new
  Hyprland, so it would need a source build on ARM + NVIDIA.
- Hyprland is Wayland only. The Spark runs an **X11** GNOME session because
  RustDesk (how the desktop is reached) works badly on Wayland.
- **Forge** (GNOME extension, v89, supports GNOME 45–49 and X11) does
  dwindle-style auto-tiling, gaps, a focus border, swap/move by keyboard,
  tabbed/stacked groups and per-workspace tiling on/off.

## Contents

| Path | What |
|---|---|
| `install.sh` | installs + patches Forge (disabled), installs `~/.local/bin/spark-tiles` (and the old name `spark-tiles` as a symlink), runs `spark-tiles prepare`. `--login-reset` also adds the login reset |
| `spark-tiles` | the on/off command |
| `forge/` | Forge v89 zip from extensions.gnome.org, pinned, with `SHA256SUMS`, and `patch-manual-split.py` (the Spark Tiles patches) |
| `spark-tiles-reset.desktop` | optional login item template: runs `spark-tiles off --login` |
| `omarchy-reference/` | Omarchy's own tiling config files, for comparison (`SOURCE.txt`) |
| `tiling-playbook.html` | browser playbook: all keys, walkthrough, troubleshooting (copy in `~/Documents/how-to/`) |

## Install (fresh box)

```bash
git clone https://github.com/HarrisonAlexander/spark-tiles.git ~/projects/spark-tiles   # private; or clone the bundle in ~/Butcher/DGX-SetUp/09-spark-tiles/
bash ~/projects/spark-tiles/install.sh          # add --login-reset if wanted
```
Then, once: **Alt+F2, type `r`, Enter** (restarts GNOME Shell on X11; windows
stay), or log out and in. GNOME only discovers a new extension at shell start.

## Use

```bash
spark-tiles on       # snapshot GNOME settings, enable Forge + Spark Tiles keys
spark-tiles off      # disable Forge, restore the snapshot exactly
spark-tiles toggle
spark-tiles status
spark-tiles keys     # cheat sheet
spark-tiles prepare  # write Forge's Spark Tiles keys without turning tiling on (install.sh does this)
```

`on` saves every GNOME setting it changes (51 keys, plus whether Ubuntu's
`tiling-assistant` was enabled) to `~/.local/state/spark-tiles/gnome-settings.snapshot`.
`off` writes them back and deletes the marker file `active`.

**SUPER = the Windows key.**

| Key | Action |
|---|---|
| `SUPER+RETURN` | terminal (ghostty) |
| `SUPER+W` / `SUPER+Q` | close window |
| `SUPER+arrows` / `+SHIFT` | focus / swap window |
| `SUPER+J` | flip the focused group side-by-side ↔ stacked |
| `SUPER+SHIFT+J` | split this tile: a new terminal opens below it |
| `SUPER+SHIFT+H` | split this tile: a new terminal opens beside it |
| `SUPER+T` | float / tile window |
| `SUPER+G` | tabbed group on/off |
| `SUPER+F` / `SUPER+ALT+F` | fullscreen / maximize |
| `SUPER+M` | minimize |
| `SUPER+-` / `SUPER+=` | wider / narrower (moves the left edge, 100px) |
| `SUPER+SHIFT+=` / `SUPER+SHIFT+-` | taller / shorter (moves the bottom edge, 100px) |
| `SUPER+CTRL+=` / `-` | bigger / smaller gaps |
| `SUPER+1..0` / `+SHIFT` | go to / send window to workspace 1–10 |
| `SUPER+TAB` / `+SHIFT` | next / previous workspace |
| `ALT+TAB` | cycle windows |
| `SUPER+drag` / `SUPER+right-drag` | move / resize |
| `SUPER+CTRL+L` | lock screen (`SUPER+L` does nothing while on) |
| `SUPER+.` | Forge preferences |

While on, GNOME also gets: 10 fixed workspaces (instead of dynamic), dock
`SUPER+number` app hotkeys off, `tiling-assistant` disabled, notification tray
on `SUPER+V` only, and GNOME's own `SUPER+arrow` grabs (mutter half-tile
left/right, maximize on `SUPER+Up`, restore on `SUPER+Down`; restore stays on
`ALT+F5`) cleared so Forge focus gets the arrows. All restored by `off`.

## Not included (yet)

- Omarchy's **scratchpad** (`SUPER+S`): needs `xdotool`/`wmctrl`.
- The **scrolling** layout: needs PaperWM, which conflicts with Forge.
- Omarchy's **scrolling/floating cycle** on `SUPER+L`: not bound. Forge's
  per-workspace tiled ↔ floating toggle (`workspace-active-tile-toggle`) was on
  `SUPER+L` until 2026-11-30, but stray presses floated workspace 1 and the
  tiling keys silently stopped working, so `on` leaves it unbound.

## Traps

- **Leaving it on across logout:** GNOME remembers enabled extensions and the
  changed keys, so the next login would come up tiled. Run `spark-tiles off`
  before logging out, or install with `--login-reset`.
- `gnome-extensions info forge@jmmaranan.com` saying "doesn't exist" right after
  install just means the shell hasn't restarted yet.
- Forge's settings schema lives inside the extension, so `gsettings` needs
  `--schemadir ~/.local/share/gnome-shell/extensions/forge@jmmaranan.com/schemas`.
- Forge's stock keys grab `Ctrl+Alt+T`, `SUPER+V`, `SUPER+L`, `SUPER+W`,
  `SUPER+Return`; `spark-tiles on` clears or remaps all of them.

- **`SUPER+→` snaps the window to the right half instead of moving focus:**
  GNOME's `toggle-tiled-right` still owns the key. Fixed in `on` since
  2026-11-30; on an older install run `spark-tiles off && spark-tiles on`.
- **Focus keys do nothing / windows not tiled:** that workspace is set to
  floating (Forge `workspace-skip-tile`, e.g. `'0'` = workspace 1), left over
  from the old `SUPER+L` toggle or set in Forge preferences. Clear it with
  `gsettings --schemadir ~/.local/share/gnome-shell/extensions/forge@jmmaranan.com/schemas set org.gnome.shell.extensions.forge workspace-skip-tile "''"`.
- Resize keys move the left/bottom edge, so on the left-most tile they can look
  reversed; resize the neighbour instead, or right-drag with `SUPER`.

- **`SUPER+SHIFT+J` seems to do nothing:** stock Forge v89 auto-split
  re-splits the focused tile by its shape when the next window opens, undoing
  the manual split. `install.sh` runs `forge/patch-manual-split.py` (idempotent)
  so a manual split wins for one window, and makes `SUPER+SHIFT+J` / `SUPER+SHIFT+H` also open
  a terminal (ghostty) below / beside so the split shows at once. GNOME Shell caches extension code:
  after patching, restart the shell (`ALT+F2`, `r`, Enter on X11). Re-run the
  patch after any Forge update. Originals kept as `window.js.orig-v89` / `keybindings.js.orig-v89`.
  A tile is always a window: there are no empty tiles.

## Verify

```bash
spark-tiles status                       # off / Forge State: INACTIVE
spark-tiles on && spark-tiles status  # on  / State: ACTIVE
spark-tiles off && gsettings get org.gnome.mutter dynamic-workspaces   # true again
```

## Renamed from omarchy-tiling

The first run of `spark-tiles` moves `~/.local/state/omarchy-tiling/` to
`~/.local/state/spark-tiles/` and the `omarchy-terminal` SUPER+RETURN shortcut
to `spark-tiles-terminal`, so a rename while tiling is ON keeps a correct
`off`. `omarchy-tiling` stays as a symlink. Spark Menu (>= the 2026-11-30
commit) reads the new paths.

## Licences

`forge/` contains Forge (GPL-3.0, github.com/forge-ext/forge) unmodified;
the patch script edits the installed copy. `omarchy-reference/` is from
Omarchy (MIT, github.com/basecamp/omarchy), see `SOURCE.txt`.
