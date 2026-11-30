"""A8 (2026-11-30): adds the A8 side menu option to _tools/bloomington/build.py.
Run once on a build.py without A8: python3 a8_patch_2026-11-30.py path/to/build.py
This is the final version (round 2 refinements: 280px rail, 12px indent, 8/12/20 spacing,
bottom fade, softer Back and pages). build.py already has it applied."""
import sys, pathlib
f = pathlib.Path(sys.argv[1]); s = f.read_text()
assert 'A8_CSS' not in s, 'already patched'

A8 = r'''
# ---------- A8 (2026-11-30) ----------
# A7's side menu design with a different rule for WHICH menu shows:
#   - On a main section (tier 1), on its pages (tier 2), and on tier 3 pages
#     with nothing under them: one "section menu". Title = the main section;
#     each tier 2 page is a bold heading with its tier 3 pages listed under it.
#     The menu is the same on all of those pages, so it does not change while
#     you move around the top of a section.
#   - On a tier 3 page that has pages under it, and anywhere deeper: A7's
#     Children menu (title = that page, its pages listed).
# Shallow sections (Research, Student Support) only ever show the section menu.
# In the section menu a chevron marks the tier 3 pages that open their own menu.
A8_CSS = \'\'\'<style id="sidenav-a8">
  /* A8 side menu (desktop only). A7's type, tightened and with rules
     (Jenn, 2026-11-30). Applies to both A8 menus (section menu and Children
     menu) so the title area does not shift when the menu changes.
     Title: 12px under it, then a 1px border/default (#EDDDC4) rule, then
     12px to the first row. Rows are 8px apart (A7: 12); each link's click
     area reaches 4px above and below so neighbors meet and never overlap
     (28px in all).
     Section menu: tier 2 pages are headings, action/sm/strong 14/20 (weight
     600, width 100), 8px above their list (12 until Jenn tightened it); rows body/xs/regular 14/20.
     A 1px rule after each group's list (see below), so it is clear
     which pages belong to which heading. Rules are drawn inside the padding
     (inset shadow) so everything stays on the 4px grid. No rule under the
     last group. */
  /* MORE-BELOW FADE (Jenn, 2026-11-30). A long section menu scrolls inside
     the rail. While there is more below, the last 48px of the rail fade
     out, so it is clear the list continues; the fade goes away at the end
     of the list. It is a mask on the rail, so nothing is drawn over the
     links and nothing moves. a8More() sets data-more. */
  @property --a8-fade { syntax: '<length>'; inherits: false; initial-value: 0px; }
  @media (min-width: 1024px) {
    /* The rail is 280px, A6's width (A7 is 260): room for the 12px indent. */
    :root { --sidenav-width: 280px; }
    #sidenav {
      -webkit-mask-image: linear-gradient(to bottom, #000 calc(100% - var(--a8-fade)), transparent 100%);
      mask-image: linear-gradient(to bottom, #000 calc(100% - var(--a8-fade)), transparent 100%);
      transition: --a8-fade 200ms ease-out;
    }
    #sidenav[data-more] { --a8-fade: 48px; }
    /* Title to its rule: 8px (12 until Jenn tightened it, 2026-11-30). */
    #sidenav a.sidenav-title { padding-bottom: 8px; }
    /* TYPE PASS (Jenn, 2026-11-30), color only. The title stays
       action/lg/strong 16/24, weight 600 (tried heading/sm/strong 700; Jenn
       went back to 600).
       - Back: text/default #343C42 (was text/strong #1F2528), a quieter
         control above the title.
       - Pages under a heading: text/default #343C42, so the text/strong
         headings stand out (same as the Children + Grandchildren versions).
       Hover, focus and the current page still turn crimson. */
    #sidenav .nav-btn-back:not(:hover):not(:focus-visible):not(:active) { color: #343C42; }
    #sidenav ul.a8-sub a.sidenav-item:not(.text-crimson):not(:hover):not(:focus-visible):not(:active) { color: #343C42; }
    #sidenav .sidenav-after-back > ul { gap: 12px; padding-top: 20px; box-shadow: inset 0 1px 0 #EDDDC4; }
    #sidenav ul a.sidenav-item::before { inset: -6px 0; }
    #sidenav .sidenav-after-back > ul.a8-list { gap: 0; }
    /* 2026-11-30 (Jenn): fewer lines. A rule only where a group's list of
       pages ends (12px above and below it). A heading that directly follows
       another heading has no rule; they sit 12px apart like rows. */
    /* Final rhythm (Jenn, 2026-11-30): 8px inside a group (heading to first
       page, and page to page), 12px between headings that follow one
       another, 20px above and below each rule (and under the title rule). */
    #sidenav .a8-group { display: flex; flex-direction: column; gap: 8px; padding: 0 0 12px; }
    #sidenav .a8-group:has(.a8-sub) { padding-bottom: 20px; }
    #sidenav .a8-group:has(.a8-sub) + .a8-group { padding-top: 20px; box-shadow: inset 0 1px 0 #EDDDC4; }
    #sidenav .a8-group:last-child { padding-bottom: 0; }
    /* 2026-11-30 (Jenn): pages under a heading are indented 12px (8 at first). */
    #sidenav ul.a8-sub { list-style: none; margin: 0; padding: 0 0 0 12px; display: flex; flex-direction: column; gap: 8px; }
    #sidenav ul.a8-sub a.sidenav-item::before { inset: -4px 0; }
    #sidenav ul.a8-sub > li::after { display: none; }
    #sidenav ul a.sidenav-item.a8-head .sidenav-item-label,
    #sidenav ul a.sidenav-item.a8-head .sidenav-item-label.is-current { font-variation-settings: 'wght' 600, 'wdth' 100; }
  }
</style>
\'\'\'
A8_JS_SWAPS = [
    # which menu a page gets
    (r"""
  function renderSidenav(slug) {
    if (slug === HOME) return '';
""",
     r"""
  /* A8: the main section whose section menu this page shows, or null when
     the page shows a Children menu instead (a tier 3 page with pages under
     it, or anything deeper). */
  function a8Section(slug) {
    if (slug === HOME || !PAGES[slug]) return null;
    const chain = [slug];
    while (PAGES[chain[0]].p && PAGES[chain[0]].p !== HOME) chain.unshift(PAGES[chain[0]].p);
    if (chain.length > 3 || (chain.length === 3 && hasKids(slug))) return null;
    return chain[0];
  }
  /* A8: is there more of the side menu below the bottom of the rail? */
  function a8More() {
    const n = document.getElementById('sidenav');
    n.toggleAttribute('data-more', n.scrollHeight - n.scrollTop - n.clientHeight > 8);
  }
  document.addEventListener('scroll', (e) => { if (e.target && e.target.id === 'sidenav') a8More(); }, { capture: true, passive: true });
  window.addEventListener('resize', a8More);
  window.addEventListener('load', a8More);
  function a8Row(c, slug, head) {
    const current = c === slug;
    const kids = !head && hasKids(c);
    return (
      `<a data-nav href="${href(c)}"${current ? ' aria-current="page"' : ''} ` +
      `class="sidenav-item${head ? ' a8-head' : ''}${kids ? ' has-subpages' : ''} ${current ? 'text-crimson' : 'text-ink'}">` +
      `<span class="sidenav-item-label t18 whitespace-normal${current ? ' is-current' : ''}">${esc(PAGES[c].l)}</span>` +
      (kids
        ? `<span class="sidenav-chevron-inline" aria-hidden="true">&#8288;<span class="sidenav-chevron-glyph"></span></span>` +
          `<span class="sr-only">, has subpages</span>`
        : '') +
      `</a>`
    );
  }
  function a8Groups(rows, slug) {
    return `<ul class="a8-list">` + rows.map((c) => {
      const grand = (PAGES[c].c || []).filter((g) => PAGES[g]);
      const sub = grand.length
        ? `<ul class="a8-sub">${grand.map((g) => `<li>${a8Row(g, slug, false)}</li>`).join('')}</ul>`
        : '';
      return `<li class="a8-group">${a8Row(c, slug, true)}${sub}</li>`;
    }).join('') + `</ul>`;
  }

  function renderSidenav(slug) {
    if (slug === HOME) return '';
    const wide = a8Section(slug);
"""),
    (r"""    const section = hasKids(slug) ? slug : (parent && parent !== HOME ? parent : slug);
    const onSection = section === slug;""",
     r"""    const section = wide || (hasKids(slug) ? slug : (parent && parent !== HOME ? parent : slug));
    const onSection = section === slug;"""),
    (r"""    return `${back}<div class="sidenav-after-back">${title}<ul>${items}</ul></div>`;""",
     r"""    return `${back}<div class="sidenav-after-back">${title}${wide ? a8Groups(rows, slug) : `<ul>${items}</ul>`}</div>`;"""),
    # the side menu's name for screen readers follows the menu shown
    (r"""      const sideSection = hasKids(slug) ? slug : (PAGES[slug].p && PAGES[slug].p !== HOME ? PAGES[slug].p : slug);""",
     r"""      const sideSection = a8Section(slug) || (hasKids(slug) ? slug : (PAGES[slug].p && PAGES[slug].p !== HOME ? PAGES[slug].p : slug));"""),
    # long section menus scroll inside the rail: a new menu starts at its top,
    # the same menu keeps its place, and the current page is never out of view
    (r"""    alignSidenavBack();
    renderHeaderNav(slug);""",
     r"""    alignSidenavBack();
    if (sidenav.dataset.cue) sidenav.scrollTop = 0;
    {
      const cur = sidenav.querySelector('[aria-current="page"]');
      if (cur && sidenav.clientHeight) {
        const r = cur.getBoundingClientRect(), n = sidenav.getBoundingClientRect();
        if (r.top < n.top || r.bottom > n.bottom) sidenav.scrollTop += r.top - n.top - (n.height - r.height) / 2;
      }
    }
    a8More();
    renderHeaderNav(slug);"""),
    # menu-change cue: the fade plays only when the menu really changes
    (r"""    const cueSection = isHome ? null : (hasKids(slug) ?""",
     r"""    const cueSection = isHome ? null : a8Section(slug) || (hasKids(slug) ?"""),
]
'''.replace("\\'\\'\\'", "'''")

anchor = '\nCTAS = """'
assert s.count(anchor) == 1
s = s.replace(anchor, A8 + anchor)

old = """    if name == 'a7':
        assert s.count(A7_ITEM_OLD) == 1, 'A7: side menu row'"""
assert s.count(old) == 1
s = s.replace(old, old.replace("name == 'a7'", "name in ('a7', 'a8')"))

old = """    if extra_css:
        assert s.count('</body>') == 1"""
assert s.count(old) == 1
s = s.replace(old, """    if name == 'a8':
        for old, new in A8_JS_SWAPS:
            assert s.count(old) == 1, 'A8: ' + old[:40]
            s = s.replace(old, new)
""" + old)

old = "print('a7', build('a7', 'a6', extra_css=A7_CSS))\n"
assert s.count(old) == 1
s = s.replace(old, old + "print('a8', build('a8', 'a6', extra_css=A7_CSS + A8_CSS))\n")
f.write_text(s)
print('patched')
