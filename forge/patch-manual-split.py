#!/usr/bin/env python3
"""omarchy-tiling patches for Forge v89 (idempotent).

1. window.js: a manual split beats auto-split for the next window. Stock
   auto-split re-splits the focused tile by its shape whenever a window opens,
   which silently undid SUPER+SHIFT+J.
2. keybindings.js: SUPER+SHIFT+J (con-split-vertical) splits the focused tile
   AND opens a terminal (ghostty) below it, so one press shows the split.
3. keybindings.js: SUPER+SHIFT+H (con-split-horizontal) does the same, opening
   the terminal beside (to the right of) the focused tile.
Usage: patch-manual-split.py [forge-extension-dir]
"""
import os, sys
ext = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/.local/share/gnome-shell/extensions/forge@jmmaranan.com")
lib = os.path.join(ext, "lib", "extension")
TERMINAL = "ghostty"

def patch(name, marker, edits):
    p = os.path.join(lib, name)
    s = open(p).read()
    if marker in s:
        print(f"{name}: already patched"); return
    if not os.path.exists(p + ".orig-v89"):
        open(p + ".orig-v89", "w").write(s)
    for old, new in edits:
        if s.count(old) != 1:
            sys.exit(f"{name}: anchor not found (Forge changed?) -> {old[:60]!r}")
        s = s.replace(old, new)
    open(p, "w").write(s)
    print(f"{name}: patched")

patch("window.js", "_manualSplitPending", [
    ('    if (autoSplit && this.focusMetaWindow) {',
     '    const manualSplit = this._manualSplitPending;  // omarchy-tiling patch\n'
     '    if (this._validWindow(metaWindow)) this._manualSplitPending = false;\n'
     '    if (autoSplit && !manualSplit && this.focusMetaWindow) {'),
    ('          this.command({ name: "Split", orientation: orientation });',
     '          this.command({ name: "Split", orientation: orientation, auto: true });'),
    ('        this.tree.split(focusNodeWindow, orientation);\n        this.renderTree("split");',
     '        this.tree.split(focusNodeWindow, orientation);\n'
     '        if (!action.auto) this._manualSplitPending = true;  // omarchy-tiling patch\n'
     '        this.renderTree("split");'),
])

patch("keybindings.js", "omarchy-tiling patch", [
    ('import GObject from "gi://GObject";',
     'import GObject from "gi://GObject";\nimport GLib from "gi://GLib";  // omarchy-tiling patch'),
    ('      "con-split-vertical": () => {\n'
     '        let actions = [{ name: "Split", orientation: "vertical" }];\n'
     '        actions.forEach((action) => {\n'
     '          this.extWm.command(action);\n'
     '        });\n',
     '      "con-split-vertical": () => {\n'
     '        let actions = [{ name: "Split", orientation: "vertical" }];\n'
     '        actions.forEach((action) => {\n'
     '          this.extWm.command(action);\n'
     '        });\n'
     f'        GLib.spawn_command_line_async("{TERMINAL}");  // omarchy-tiling patch: show the split\n'),
])

patch("keybindings.js", "omarchy-tiling patch: show the side split", [
    ('      "con-split-horizontal": () => {\n'
     '        let actions = [{ name: "Split", orientation: "horizontal" }];\n'
     '        actions.forEach((action) => {\n'
     '          this.extWm.command(action);\n'
     '        });\n',
     '      "con-split-horizontal": () => {\n'
     '        let actions = [{ name: "Split", orientation: "horizontal" }];\n'
     '        actions.forEach((action) => {\n'
     '          this.extWm.command(action);\n'
     '        });\n'
     f'        GLib.spawn_command_line_async("{TERMINAL}");  // omarchy-tiling patch: show the side split\n'),
])
