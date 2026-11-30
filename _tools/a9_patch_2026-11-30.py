"""A9 (2026-11-30): adds the A9 side menu option to _tools/bloomington/build.py.
A9 = A8 with no lines between groups: every tier 2 page sits the same distance
from the next, whether or not it has pages under it. Needs A8 in build.py.
Run once: python3 a9_patch_2026-11-30.py path/to/build.py"""
import sys, pathlib
f = pathlib.Path(sys.argv[1]); s = f.read_text()
assert 'A8_CSS' in s and 'A9_CSS' not in s
A9 = r"""
# ---------- A9 (2026-11-30) ----------
# A8 with no lines between groups (Jenn: lines grouped some children together
# in ways that were not intended). Every tier 2 page is the same distance from
# the next one, whether or not it lists pages. The line under the menu title
# was kept at first, then removed too (Jenn: no borders at all).
A9_CSS = '''<style id="sidenav-a9">
  @media (min-width: 1024px) {
    /* No line under the title either: 20px from the title to the first
       row, A7's value. */
    #sidenav a.sidenav-title { padding-bottom: 0; }
    #sidenav .sidenav-after-back > ul { padding-top: 20px; box-shadow: none; }
    /* Type and spacing so groups do not run together without lines
       (Jenn, 2026-11-30):
       - Tried an 18px title and 16px headings; Jenn went back to A8's
         sizes (title action/lg/strong 16/24, headings action/sm/strong 14/20).
       - 20px from the title to the first heading (A7's value) and 20px
         between groups (tried 16, then 24). Inside a group stays 8px. */
    /* Every group: no rule, 20px to the next group (tried 16 and 24; 8px
       is used inside a group). The last group ends flush. */
    #sidenav .a8-group,
    #sidenav .a8-group:has(.a8-sub),
    #sidenav .a8-group:has(.a8-sub) + .a8-group { padding: 0 0 20px; box-shadow: none; }
    #sidenav .a8-group:last-child { padding-bottom: 0; }
  }
</style>
'''
"""
anchor = '\nCTAS = """'
assert s.count(anchor) == 1
s = s.replace(anchor, A9 + anchor)
for old, new in [
    ("    if name in ('a7', 'a8'):", "    if name in ('a7', 'a8', 'a9'):"),
    ("    if name == 'a8':\n        for old, new in A8_JS_SWAPS:", "    if name in ('a8', 'a9'):\n        for old, new in A8_JS_SWAPS:"),
    ("print('a8', build('a8', 'a6', extra_css=A7_CSS + A8_CSS))\n", "print('a8', build('a8', 'a6', extra_css=A7_CSS + A8_CSS))\nprint('a9', build('a9', 'a6', extra_css=A7_CSS + A8_CSS + A9_CSS))\n"),
]:
    assert s.count(old) == 1, old
    s = s.replace(old, new)
f.write_text(s); print('patched')
