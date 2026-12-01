"""A10 (2026-12-01): adds the A10 side menu option to _tools/bloomington/build.py.
A10 = A9 (same menus, every depth) restyled from Jenn's Figma frame 14899:15017
(Rivet 3 Components (cleaning), page "Menu + Header Bar TEST"). Needs A9 in build.py.
Run once: python3 a10_patch_2026-12-01.py path/to/build.py"""
import sys, pathlib
f = pathlib.Path(sys.argv[1]); s = f.read_text()
assert 'A9_CSS' in s and 'A10_CSS' not in s
A10 = r"""
# ---------- A10 (2026-12-01) ----------
# A9's menus with the look from Jenn's Figma frame 14899:15017.
A10_CSS = '''<style id="sidenav-a10">
  /* A10 (Jenn's Figma 14899:15017). Desktop only.
     - Menu title: action/lg/strong 16/24, weight 600 (A9: 18px).
     - 16px from the title to the first heading (A9: 20).
     - Headings: action/sm/strong 14/20, weight 600, text/default #343C42
       (A9: 16px regular, text/strong). The current heading turns crimson
       and underlined; it is already bold, so it keeps its normal width.
     - 16px between groups (A9: 20); 8px inside a group, as A9.
     - Pages under a heading: a 2px color/base/light (#E0E0E0) line down the
       left of the list; the line counts inside the 12px indent (line + 10px),
       so the names start 12px in and stay on the 4px grid (Figma had line +
       12px = 14px in; Jenn: fix so it is on the grid).
     All side menu text stays width 100, as in every other option. */
  @media (min-width: 1024px) {
    #sidenav a.sidenav-title,
    #sidenav a.sidenav-title .sidenav-title-label { font-size: 16px; line-height: 24px; }
    #sidenav .sidenav-after-back > ul { padding-top: 16px; }
    #sidenav .a8-group,
    #sidenav .a8-group:has(.a8-sub),
    #sidenav .a8-group:has(.a8-sub) + .a8-group { padding: 0 0 16px; }
    #sidenav .a8-group:last-child { padding-bottom: 0; }
    #sidenav ul a.sidenav-item.a8-head .sidenav-item-label,
    #sidenav ul a.sidenav-item.a8-head .sidenav-item-label.is-current { font-size: 14px; line-height: 20px; font-variation-settings: 'wght' 600, 'wdth' 100; }
    #sidenav ul a.sidenav-item.a8-head:not(.text-crimson):not(:hover):not(:focus-visible):not(:active) { color: #343C42; }
    #sidenav ul.a8-sub { border-left: 2px solid #E0E0E0; padding-left: 10px; }
  }
</style>
'''
"""
anchor = '\nCTAS = """'
assert s.count(anchor) == 1
s = s.replace(anchor, A10 + anchor)
for old, new in [
    ("    if name in ('a7', 'a8', 'a9'):", "    if name in ('a7', 'a8', 'a9', 'a10'):"),
    ("name not in ('a8', 'a9'):", "name not in ('a8', 'a9', 'a10'):"),
    ("    if name in ('a8', 'a9'):", "    if name in ('a8', 'a9', 'a10'):"),
    ("    if name == 'a9':", "    if name in ('a9', 'a10'):"),
    ("print('a9', build('a9', 'a6', extra_css=A7_CSS + A8_CSS + A9_CSS))\n",
     "print('a9', build('a9', 'a6', extra_css=A7_CSS + A8_CSS + A9_CSS))\nprint('a10', build('a10', 'a6', extra_css=A7_CSS + A8_CSS + A9_CSS + A10_CSS))\n"),
]:
    assert s.count(old) == 1, old
    s = s.replace(old, new)
f.write_text(s); print('patched')
