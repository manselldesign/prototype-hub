import re, json, os, pathlib, html
HERE = pathlib.Path(__file__).resolve().parent
H = HERE.parents[1]  # the prototype-hub folder
SRC = H/'v1.3'; DST = H/'v1.3-bloomington'
SITE_NAME = 'Indiana University Bloomington'
CHROME = 143  # real page header + footer, taken off the measured total

# ---------- data ----------
rows = [l.split('|') for l in open(HERE/'data.txt', encoding='utf8').read().rstrip('\n').split('\n')]
pages = {'index': {'t': SITE_NAME, 'l': 'Home', 'v': 0, 'c': [], 'h': 'Where impact takes shape', 'n': 9771 - CHROME, 'u': '/'}}
stack = [('index', '/')]  # (slug, dir)
for d, rel, label, h1, total in rows:
    d = int(d); stack = stack[:d + 1]
    pslug, pdir = stack[-1]
    path = pdir + rel
    slug = path.strip('/').replace('.html', '').replace('/', '-')
    assert slug not in pages, slug
    pages[slug] = {'t': f'{label} - {SITE_NAME}', 'l': label, 'v': d + 1, 'p': pslug, 'h': label if h1 == '=' else h1, 'n': int(total) - CHROME, 'u': path}
    pages[pslug].setdefault('c', []).append(slug)
    stack.append((slug, path if path.endswith('/') else pdir))
for p in pages.values():
    if 'c' in p and not p['c']: del p['c']
SITE = {'home': 'index', 'pages': pages}
TOP = pages['index']['c']
print(len(pages), 'pages;', TOP)

POPULAR = ['admissions-apply', 'cost-aid-cost-attendance', 'academics-calendars', 'admissions-visit', 'campus-life-housing-dining']
for s in POPULAR: assert s in pages, s

JS_FUNCS = r'''
  /* =========================================================================
     Bloomington IA (2026-11-23). The navigation is bloomington.iu.edu's own
     menu tree. Page content is not reproduced: each page keeps its real
     headline and breadcrumbs, and the rest of the column is cream
     placeholder boxes stacked to the real page's length (PAGES[slug].n,
     measured at 1440px wide).
     ========================================================================= */
  function renderPlaceholderPage(slug, p) {
    const stack = `<p class="sr-only">Page content is not shown in this prototype.</p>` +
                  `<div class="ph-stack" aria-hidden="true"></div>`;
    if (slug === HOME) {
      return (
        `<div class="rvt-hero rvt-hero--statement bg-white pb-16">` +
        `<div class="mx-auto max-w-[1600px] px-4 lg:px-20">` +
        `<div class="flex flex-col items-center pb-8 pt-16 text-center lg:pt-[108px]">` +
        `<h1 class="rvt-hero__title hero-title-display text-crimson">${esc(p.h)}</h1>` +
        `</div>${stack}</div></div>`
      );
    }
    const h1Class = p.v <= 1 ? 'hero-title-display' : 'hero-title';
    return (
      `<div class="rvt-hero rvt-hero--feature interior-content px-4 pb-10 pt-6 lg:pb-12 lg:pl-[60px] lg:pr-10">` +
      renderBreadcrumbs(slug) +
      `<h1 class="rvt-hero__title ${h1Class} text-crimson">${esc(p.h)}</h1>` +
      stack +
      `</div>`
    );
  }
  function placeholderBlock(kind, h) {
    const bar = (w) => `<span class="ph-bar" style="width:${w}%"></span>`;
    let inner = '';
    if (kind === 'text') {
      const n = Math.max(0, Math.floor((h - 48 - 40) / 24));
      const widths = [100, 96, 100, 92, 98, 64];
      inner = `<span class="ph-bar ph-bar--head" style="width:38%"></span>` +
        Array.from({ length: n }, (_, i) => bar(i === n - 1 ? 58 : widths[i % widths.length])).join('');
    } else if (kind === 'list') {
      const n = Math.max(1, Math.floor((h - 48 + 16) / 24));
      inner = Array.from({ length: n }, (_, i) => {
        const sub = i % 4 >= 2;
        return `<span class="ph-row${sub ? ' ph-row--sub' : ''}"><span class="ph-dot"></span>${bar(sub ? 56 : 70)}</span>`;
      }).join('');
    } else if (kind === 'cards') {
      inner = `<span class="ph-cards">` + [0, 1, 2].map(() =>
        `<span class="ph-card"><span class="ph-bar ph-bar--head" style="width:60%"></span>${bar(100)}${bar(82)}</span>`).join('') + `</span>`;
    }
    return `<div class="ph ph--${kind}" style="height:${h}px">${inner}</div>`;
  }
  function fillPlaceholders(slug) {
    const stack = main.querySelector('.ph-stack');
    if (!stack) return;
    const target = PAGES[slug].n || 1200;
    stack.innerHTML = '';
    // main is stretched by the page layout, so measure its content instead.
    let left = target - main.firstElementChild.offsetHeight;
    let seed = 0;
    for (const ch of slug) seed = (seed * 31 + ch.charCodeAt(0)) >>> 0;
    const kinds = [['text', 228], ['media', 360], ['list', 180], ['cards', 264], ['text', 180], ['list', 228]];
    const gap = 32;
    let out = '';
    let i = seed % kinds.length;
    let first = true;
    while (left > 0) {
      let [k, h] = kinds[i % kinds.length];
      i += 1;
      // Right under the headline the first box is always plain lines.
      if (first) { k = 'text'; h = 228; }
      const need = h + (first ? 0 : gap);
      if (left - need < 120) { h = Math.max(48, Math.round((left - (first ? 0 : gap)) / 4) * 4); left = 0; if (h < 150 && !first) k = 'media'; }
      else left -= need;
      out += placeholderBlock(k, h);
      first = false;
    }
    stack.innerHTML = out;
  }

'''

CSS = '''<style id="bloomington-placeholders">
  /* hero-callout-headline (2026-11-23, Jenn): the headline on detail pages
     (every page below a main section) uses the Rivet Hero Callout headline
     style, display/lg/strong (Figma rvt-hero-callout 13491:17647): 29px on
     phones to 48px on desktop, line 32 to 52, Bold 700, width 100. It was
     the same size but heavier (750) and narrower (width 87.5). */
  main .rvt-hero__title.hero-title { font-weight: 700; font-stretch: 100%; }
  /* headline-wrap (2026-11-23, Jenn): page headlines wrap sooner so they
     do not run the full width of the page and pull focus. The limit is 14
     times the text size (672px for a 48px headline, about 30 characters;
     406px on phones), and lines are balanced so no line is much longer
     than the others. Applies to detail-page headlines and the italic main
     section and home headlines. */
  main .rvt-hero__title { max-width: 14em; text-wrap: balance; }
  /* Detail-page headlines can run a bit longer (Jenn, 2026-11-23): the
     Hero Callout headline limit, 920px. The italic main section and home
     headlines keep the 14em limit above; home is the exception below. */
  main .rvt-hero__title.hero-title { max-width: 920px; }
  /* The home page headline is centered and uses the full width, so it
     stays on one line when there is room (Jenn, 2026-11-23). */
  main .rvt-hero--statement .rvt-hero__title { max-width: none; }
  /* Underlines (2026-11-23, Jenn): every underline (selected, current
     page, hover, focus; header, drop-downs, mega menus, side menu,
     breadcrumbs, footer) is the same 1px line at the same distance from
     the text: the font's own underline spot, as in the side menu. Before,
     the header and menu links sat 2-3px lower and each line took its
     thickness from its text size. */
  html body * {
    text-decoration-thickness: 1px !important;
    text-underline-position: from-font !important;
    text-underline-offset: 0 !important;
  }
  /* Long mega menus: the open menu is never taller than the screen below
     the header, and scrolls inside itself so every link can be reached. */
  .mega-panel {
    max-height: calc(100vh - var(--header-h));
    max-height: calc(100dvh - var(--header-h));
    overflow-y: auto;
    overscroll-behavior: contain;
  }
  /* Header lockup = Figma _rvt-logo-lockup, Type=Campus, Color=Default:
     44px mark, 6px gap, then two lines 2px apart (1px above).
     component/lockup/campus-title 16/16, wght 600, wdth 40, +0.25px, caps.
     component/lockup/campus-name  14/14, wght 350, wdth 40, caps. */
  .lockup-text { display: flex; flex-direction: column; gap: 2px; padding-top: 1px; color: #000000; text-transform: uppercase; white-space: nowrap; }
  .lockup-campus-title { font-size: 16px; line-height: 16px; letter-spacing: 0.25px; font-variation-settings: 'wght' 600, 'wdth' 40; }
  .lockup-campus-name { font-size: 14px; line-height: 14px; letter-spacing: 0; font-variation-settings: 'wght' 350, 'wdth' 40; }
  /* Cream placeholder boxes that stand in for page content. */
  .ph-stack { display: flex; flex-direction: column; gap: 32px; margin-top: 32px; max-width: 54rem; }
  .rvt-hero--statement .ph-stack { max-width: none; margin-top: 0; }
  .ph { box-sizing: border-box; overflow: hidden; background: #FAF6EF; padding: 24px; display: flex; flex-direction: column; gap: 16px; }
  .ph-bar { display: block; height: 8px; background: #EDDDC4; flex: none; }
  .ph-bar--head { height: 16px; margin-bottom: 8px; }
  .ph-row { display: flex; align-items: center; gap: 12px; height: 8px; flex: none; }
  .ph-row--sub { padding-left: 32px; }
  .ph-dot { width: 8px; height: 8px; border-radius: 50%; background: #EDDDC4; flex: none; }
  .ph-row--sub .ph-dot { background: transparent; box-shadow: inset 0 0 0 1.5px #EDDDC4; }
  .ph-cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; height: 100%; }
  .ph-card { display: flex; flex-direction: column; gap: 16px; padding: 20px; box-shadow: inset 0 0 0 1px #EDDDC4; background: #fff; }
  @media (max-width: 639px) { .ph-cards { grid-template-columns: 1fr; } .ph-card:nth-child(n+2) { display: none; } }
</style>
'''

C_JS = r'''    /* C1: four columns. Column 1 is Overview and Close, as in
       B13. Pages with pages under them are sorted by how many they have
       (most first, ties A to Z) and fill the next columns row by row.
       Pages with nothing under them are stacked A to Z in the column right
       after the last one used in the first row, never further right.
       2026-11-23: that stack sits under a "More in {section}" line (left
       out when the stack is the only thing in the menu). */
    const count = (s) => (PAGES[s].c || []).filter((g) => PAGES[g]).length;
    const all = (PAGES[sectionSlug].c || []).filter((s) => PAGES[s]);
    const byName = (a, b) => PAGES[a].l.localeCompare(PAGES[b].l);
    const groups = all.filter((s) => count(s) > 0).sort((a, b) => count(b) - count(a) || byName(a, b));
    const leaves = all.filter((s) => count(s) === 0).sort(byName);
    const per = leaves.length ? Math.min(groups.length, 2) : 3;
    /* The groups sit in their own grid, so a long stack beside them cannot
       stretch their rows off the 4px grid. */
    const cells = groups.length
      ? `<div class="mega-groups" style="grid-column:1 / span ${per};grid-template-columns:repeat(${per},minmax(0,1fr))">${groups.map(col).join('')}</div>`
      : '';
    const more = groups.length
      ? `<p class="mega-more" id="mega-more-label">More in ${esc(sectionNavLabel(sectionSlug))}</p>`
      : '';
    const side = leaves.length
      ? `<div class="mega-leaves"${more ? ' role="group" aria-labelledby="mega-more-label"' : ''} style="grid-column:${per + 1}">${more}${leaves.map(col).join('')}</div>`
      : '';
    return `<div class="mega-layout mega-c-layout">${overview}<div class="mega-grid">${cells}${side}</div></div>`;
'''

C_CSS = '''<style id="mega-c">
  /* C1: Overview and Close in column 1 (B13), then three equal columns.
     Spacing (4px grid, 2026-11-23): 12px from a heading to its list (from
     B13); in the stack of pages with nothing under them, 12px from the
     "More in" line to the first link and 12px between links.
     "More in" line: 14/20 regular, body #343C42, same as the page links, in
     a 24px row (2px above and below) so it sits level with the headings
     beside it and the first link starts level with their first page link. */
  .mega-c-layout .mega-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); column-gap: 48px; row-gap: 40px; justify-content: stretch; }
  .mega-c-layout .mega-groups { display: grid; column-gap: 48px; row-gap: 40px; align-content: start; min-width: 0; }
  .mega-c-layout .mega-leaves { display: flex; flex-direction: column; align-items: flex-start; gap: 12px; min-width: 0; }
  .mega-c-layout .mega-more { margin: 0; padding: 2px 0; font-size: 14px; line-height: 20px; font-weight: 350; font-variation-settings: 'wght' 350, 'wdth' 115; color: #343C42; }
  @media (max-width: 1279px) { .mega-c-layout .mega-grid, .mega-c-layout .mega-groups { column-gap: 24px; } }
</style>
'''

A7_CSS = '''<style id="sidenav-a7">
  /* A7 (2026-11-23): alt side menu, Children only. Figma _rvt-sidebar-menu
     14754:4280. Desktop only; the phone menu is A6's.
     Rail 260px (A6 is 280), 20px above Back (the same spot as every other
     version; 8px until 2026-11-24), 24px sides and bottom.
     Back: 12px arrow, 8px gap, action/sm/strong 14/20.
     Title: 28px under Back (the versions with a rule have 20; +8 because no
     rule separates them here), action/lg/strong 16/24, no rule under it.
     Rows: body/xs/regular 14/20, no rules between them, chevron 4px after
     the label (round 3 tried it in front; round 4 put it back). All side
     menu text is width 100.
     Round 2 (Figma 14755:4462): the title is underlined when it is the
     page you are on (as before; underline now from-font); 20px from the
     title to the first row (16px until 2026-11-24); rows are one 20px line with 16px between them (12px until 2026-11-23 4:45 pm)
     (each link's click area still reaches 8px above and below, 36px in
     all); the chevron sits 0.75px low (Figma: 1.5px above it in a centered
     box) so it reads centered on the text. */
  /* The chevron drawing (Rivet rvt-chevron-right-12) as a mask, so it takes
     the link's color in every state. */
  #sidenav ul a.sidenav-item .sidenav-chevron-glyph {
    display: inline-block; width: 12px; height: 12px; margin-left: 4px;
    background-color: currentColor;
    -webkit-mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 12'%3E%3Cpath d='M9.09668 6L4.42578 11.5205L2.89844 10.2295L6.47656 6L2.89844 1.77051L4.42578 0.479492L9.09668 6Z'/%3E%3C/svg%3E") no-repeat center / 12px 12px;
    mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 12'%3E%3Cpath d='M9.09668 6L4.42578 11.5205L2.89844 10.2295L6.47656 6L2.89844 1.77051L4.42578 0.479492L9.09668 6Z'/%3E%3C/svg%3E") no-repeat center / 12px 12px;
    /* Visual middle of the words: halfway between the middle of the
       capitals and the middle of the lowercase letters. vertical-align puts
       the box's middle on the middle of the capitals (browsers snap it to
       whole pixels); the 0.75px shift lowers it to the visual middle (the
       same 0.75px as Figma 14755:4462). */
    vertical-align: -1px;
    transform: translateY(0.75px);
  }
  @media (min-width: 1024px) {
    :root { --sidenav-width: 260px; }
    #sidenav#sidenav { padding-top: 20px; padding-bottom: 24px; }
    #sidenav .nav-btn-back { gap: 8px; }
    #sidenav .t-sidenav-back { font-variation-settings: 'wght' 600, 'wdth' 100; }
    #sidenav .sidenav-after-back { padding-top: 28px; }
    /* 2026-11-24: the title is 8px lower than in the other versions, so the
       page column follows it (64 -> 72): breadcrumbs, and the heading on
       top-level pages, stay level with the menu title. The title is a 24px
       line and the breadcrumbs a 20px line, so the breadcrumbs get a 2px
       visual shift to sit on the title's exact center (nothing else moves). */
    body.has-sidenav .interior-content { padding-top: 72px; }
    body.has-sidenav .crumbs-trail { position: relative; top: 2px; }
    /* 2026-11-24 (Jenn): tried a thin rule under the title (4px, then 8px
       below it); went back to no rule and added 4px between the title and
       the list instead (16 -> 20). */
    #sidenav a.sidenav-title { border-bottom: 0; padding-bottom: 0; }
    #sidenav a.sidenav-title,
    #sidenav a.sidenav-title .sidenav-title-label { font-size: 16px; line-height: 24px; font-variation-settings: 'wght' 600, 'wdth' 100; }
    #sidenav .sidenav-after-back > ul > li::after { display: none; }
    #sidenav a.sidenav-title .sidenav-title-label { text-underline-position: from-font; }
    /* 2026-11-24 (Jenn): rows 12px apart (was 16). Each link's click area
       reaches 6px above and below (was 8), so neighbors meet and never overlap
       (32px in all). */
    #sidenav .sidenav-after-back > ul { display: flex; flex-direction: column; gap: 12px; padding-top: 20px; }
    #sidenav ul a.sidenav-item { position: relative; padding: 0; gap: 4px; }
    #sidenav ul a.sidenav-item::before { content: ''; position: absolute; inset: -6px 0; }
    #sidenav ul a.sidenav-item .sidenav-item-label { font-variation-settings: 'wght' 350, 'wdth' 100; }
    /* Round 4 (Jenn): the chevron is back after the page name and hugs the
       text: it rides inline, 4px after the last word, and can never drop
       to a line of its own (the build swaps A6's end-of-row chevron for an
       inline one, see A7_ITEM_NEW). On a name that wraps it follows the
       last word. Its middle sits halfway between the middle of the
       capitals and the middle of the lowercase (see .sidenav-chevron-glyph). */
    #sidenav ul a.sidenav-item { display: block; }
    #sidenav ul a.sidenav-item .sidenav-item-label { display: inline; }
    /* 2026-11-24 (Jenn): the page you are on is bold but must take up the same
       room as the regular text, so nothing shifts when it is selected. Bold
       (600) runs about 4.7% wider than regular (350) at 14px; width 69 cancels
       that (measured over the menu labels: 0.0px average difference, at most
       about 1px on any one label). */
    #sidenav ul a.sidenav-item .sidenav-item-label.is-current { font-variation-settings: 'wght' 600, 'wdth' 69; }
  }
  /* MENU-CHANGE CUE (2026-11-24). Testers did not notice the side menu had
     swapped to a new list. When the side menu shows a different list, the
     whole menu (Back, title and list together) fades in once: 500ms, on the
     curve the mega menus open with. Opacity only: nothing moves, nothing
     blurs, no color change, no layout shift, no row-by-row cascade. The
     page itself appears right away.
     Moving between pages in the SAME menu: no fade. First page load: no fade.
     Reduced motion: the same fade, shortened to 150ms.
     The links are in the page from the start, so keyboard and screen reader
     users never wait on the fade. render() sets data-cue (see A7_JS_SWAPS). */
  @keyframes menu-fade-in { from { opacity: 0; } }
  #sidenav[data-cue] > * { animation: menu-fade-in 500ms cubic-bezier(0.32, 0.08, 0.24, 1); }
  @media (prefers-reduced-motion: reduce) {
    #sidenav[data-cue] > * { animation-duration: 150ms; animation-timing-function: ease-out; }
  }
  /* Header drop-down (2026-11-24): opening slowed from 200ms to 300ms and
     moved off the small spring onto the same curve as the side menu fade,
     so the two read as one family. Still fades in and moves 6px down;
     closing is still instant. Inside no-preference so A6's reduced-motion
     rule (the panel just appears) still wins. */
  @media (prefers-reduced-motion: no-preference) {
    .masthead-nav-item.is-mega-open .nav-dropdown {
      transition:
        opacity 300ms cubic-bezier(0.32, 0.08, 0.24, 1),
        transform 300ms cubic-bezier(0.32, 0.08, 0.24, 1),
        visibility 0s;
    }
  }
</style>
'''
# A7 swaps A6's end-of-row chevron for one that rides inline after the name.
# The word joiner (&#8288;) inside it has no width and cannot start a line,
# so the chevron always stays with the last word.
A7_ITEM_OLD = '''          (kids
            ? `<span class="sr-only">, has subpages</span>` +
              `<span class="flex h-5 w-3 shrink-0 items-center" aria-hidden="true">` +
              `<span class="sidenav-chevron block size-3">${SIDENAV_CHEVRON}</span></span>`
            : '') +
'''
A7_ITEM_NEW = '''          (kids
            ? `<span class="sidenav-chevron-inline" aria-hidden="true">&#8288;<span class="sidenav-chevron-glyph"></span></span>` +
              `<span class="sr-only">, has subpages</span>`
            : '') +
'''

# A7 menu-change cue (2026-11-24): render() remembers which section the side
# menu last showed and sets data-cue on #sidenav only when it differs, so the
# fade in A7_CSS plays for a new menu and not for a new page in the same menu.
A7_JS_SWAPS = [
    (r"""
  function render() {""",
     r"""
  // MENU-CHANGE CUE (A7): which section the side menu last showed, so
  // render() can tell a new menu from a new page in the same menu.
  let cueLastSection = null;
  let cueReady = false; // no cue on the first paint

  function render() {"""),
    (r"""    backAnimating = 0;
    sidenav.innerHTML = isHome ? '' : renderSidenav(slug);""",
     r"""    backAnimating = 0;
    const cueSection = isHome ? null : (hasKids(slug) ? slug : (PAGES[slug].p && PAGES[slug].p !== HOME ? PAGES[slug].p : slug));
    if (cueReady && cueSection && cueSection !== cueLastSection) sidenav.dataset.cue = 'fade';
    else delete sidenav.dataset.cue;
    cueLastSection = cueSection; cueReady = true;
    sidenav.innerHTML = isHome ? '' : renderSidenav(slug);"""),
]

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
A8_CSS = '''<style id="sidenav-a8">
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
'''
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
    /* Children only menu: always starts from its top, never at the current page (Jenn, 2026-11-30). */
    if (sidenav.dataset.cue || !a8Section(slug)) sidenav.scrollTop = 0;
    else {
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
    #sidenav a.sidenav-title,
    #sidenav a.sidenav-title .sidenav-title-label { font-size: 18px; line-height: 24px; }
    #sidenav ul a.sidenav-item.a8-head .sidenav-item-label { font-size: 16px; line-height: 24px; font-variation-settings: 'wght' 350, 'wdth' 100; }
    #sidenav ul a.sidenav-item.a8-head .sidenav-item-label.is-current { font-variation-settings: 'wght' 600, 'wdth' 69; }
    /* Type and spacing so groups do not run together without lines
       (Jenn, 2026-11-30):
       - Menu title: action/xl/strong 18/24, weight 600. Same 24px line, so
         the breadcrumbs stay centered on it.
       - Headings (tier 2): action/lg/regular 16/24, weight 350, text/strong
         (not bold; the size and darker color set them apart from the 14px
         text/default pages under them). The current page still turns bold
         crimson, as on every other row.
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
# A9 (2026-11-30, Jenn): the section menu pattern repeats at every depth, in
# pairs of tiers: 1+2, 3+4, 5+6. A menu belongs to a page on an odd tier (1, 3,
# 5); it lists that page's children as headings with their children under
# them. Pages on the next tier, and pages two tiers down with nothing under
# them, show the same menu. A page two tiers down WITH pages under it starts
# its own menu. A8's Children-only menu is no longer used.
A9_JS_SWAPS = [
    (r'''    if (chain.length > 3 || (chain.length === 3 && hasKids(slug))) return null;
    return chain[0];''',
     r'''    // A9: menus come in pairs of tiers (1+2, 3+4, 5+6).
    const t = chain.length;                    // tier of this page
    if (t % 2 === 0) return chain[t - 2];      // even tier: its parent's menu
    if (t === 1 || hasKids(slug)) return slug; // odd tier with pages: its own menu
    return chain[t - 3];                       // odd tier, nothing under it: grandparent's menu'''),
]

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

CTAS = """
              <a data-nav href="#/admissions-visit" class="masthead-cta">
                <span class="t16">Visit</span>
                <span data-icon="arrow-right" class="block size-3 shrink-0"></span>
              </a>
              <a data-nav href="#/admissions-apply" class="masthead-cta">
                <span class="t16">Apply</span>
                <span data-icon="arrow-right" class="block size-3 shrink-0"></span>
              </a>"""
DRAWER_CTAS = """
          <a data-nav href="#/admissions-visit"
             class="nav-btn nav-btn-cta w-full border border-crimson text-crimson sm:flex-1">
            <span class="t14 flex-1">Visit</span>
            <span data-icon="arrow-right" class="block size-4 shrink-0"></span>
          </a>
          <a data-nav href="#/admissions-apply"
             class="nav-btn nav-btn-cta w-full border border-crimson text-crimson sm:flex-1">
            <span class="t14 flex-1">Apply</span>
            <span data-icon="arrow-right" class="block size-4 shrink-0"></span>
          </a>"""

def sub1(s, pat, rep, name, flags=0, count=1):
    s2, n = re.subn(pat, lambda m: rep if isinstance(rep, str) else rep(m), s, count=count, flags=flags)
    assert n >= 1, f'missing: {name}'
    return s2

def popular_li(slug):
    return ('          <li>\n'
            f'            <a data-nav href="#/{slug}"\n'
            '               class="flex items-center gap-2 border-t border-cream pt-[11px] pb-3 shadow-[0_1px_0_#EDDDC4] t15 text-ink lg:hover:underline">\n'
            f'              <span class="min-w-0 flex-1">{html.escape(pages[slug]["l"])}</span>\n'
            '              <span data-icon="arrow-right" class="block size-4 shrink-0" aria-hidden="true"></span>\n'
            '            </a>\n          </li>\n')

def build(name, src=None, c=False, c_js=None, extra_css=''):
    s = (SRC/(src or name)/'index.html').read_text()
    # data
    s = sub1(s, r'const SITE = \{.*\};?\n', '    const SITE = ' + json.dumps(SITE, ensure_ascii=False, separators=(',', ':')).replace('\\', '\\\\') + ';\n', 'SITE')
    s = s.replace('const SITE =     const SITE', 'const SITE')
    s = re.sub(r'^ *    const SITE = ', '    const SITE = ', s, count=1, flags=re.M)
    nav = '  const HEADER_NAV = [\n' + ''.join(f"    [{json.dumps(t)}, {json.dumps(pages[t]['l'])}],\n" for t in TOP) + '  ].filter(([slug]) => PAGES[slug]);\n'
    s = sub1(s, r'  const HEADER_NAV = \[.*?\]\.filter\(\(\[slug\]\) => PAGES\[slug\]\);\n', nav, 'HEADER_NAV', re.S)
    s = sub1(s, r'  const TB_COPY = \{.*?\n  \};\n(?=  function copyFor)', '  const TB_COPY = {};\n', 'TB_COPY', re.S)
    # content
    s = sub1(s, r'(?=  /\*\* Home hero)', JS_FUNCS, 'insert funcs')
    s = sub1(s, r'  function renderHome\(p\) \{\n', '  function renderHome(p) {\n    return renderPlaceholderPage(HOME, p);\n', 'renderHome')
    s = sub1(s, r'  function renderInterior\(slug, p\) \{\n', '  function renderInterior(slug, p) {\n    return renderPlaceholderPage(slug, p);\n', 'renderInterior')
    s = sub1(s, r"(      if \(typeof fitCrumbs === 'function'\) fitCrumbs\(\);\n)", lambda m: m.group(1) + "      { const sl = currentSlug(); if (sl !== null) fillPlaceholders(sl); }\n", 'refill')
    s = sub1(s, r'(    main\.innerHTML = isHome \? renderHome\(p\) : renderInterior\(slug, p\);\n)', lambda m: m.group(1) + '    fillPlaceholders(slug);\n', 'fill')
    # A6 drop-downs: with 8 sections the last menus would run off the right
    # edge while closed and add a sideways scroll, so place them all up front.
    if 'function placeDropdown(item)' in s:
        place = "document.querySelectorAll('.masthead-nav-item').forEach((it) => placeDropdown(it));"
        s = sub1(s, r"(    renderHeaderNav\(slug\);\n    closeMega\(\);\n)", lambda m: m.group(1) + "    " + place + "\n", 'place on render')
        s = sub1(s, r"(      \{ const sl = currentSlug\(\); if \(sl !== null\) fillPlaceholders\(sl\); \}\n)", lambda m: m.group(1) + "      " + place + "\n", 'place on remeasure')
        s = sub1(s, r"(  window\.addEventListener\('load', remeasureLayout\);\n)", lambda m: m.group(1) + "  window.addEventListener('resize', remeasureLayout);\n", 'resize')
    # chrome
    # Header buttons: Visit and Apply, in the same button design as v1.3.
    s = sub1(s, r'(<div class="masthead-ctas">).*?(\s*</div>\n)', lambda m: m.group(1) + CTAS + m.group(2), 'ctas', re.S)
    s = sub1(s, r'(<div class="drawer-ctas[^>]*>).*?(\s*</div>\n)', lambda m: m.group(1) + DRAWER_CTAS + m.group(2), 'drawer ctas', re.S)
    s = sub1(s, r'(<h2 id="popular-searches-heading"[^>]*>Popular searches</h2>\n\s*<ul class="pt-2">\n).*?(        </ul>)', lambda m: m.group(1) + ''.join(popular_li(x) for x in POPULAR) + m.group(2), 'popular', re.S)
    n = s.count('Indiana Zooniversity'); assert n >= 5, n
    s = s.replace('Indiana Zooniversity', SITE_NAME)
    old = '<span class="rvt-lockup__title t1">' + SITE_NAME + '</span>'
    assert s.count(old) == 1, 'lockup'
    s = s.replace(old, '<span class="lockup-text"><span class="lockup-campus-title">Indiana University</span>'
                       '<span class="lockup-campus-name">Bloomington</span></span>')
    s = s.replace('</body>\n</html>', CSS + '</body>\n</html>') if '</body>\n</html>' in s else s.replace('</body>', CSS + '</body>')
    assert 'bloomington-placeholders' in s
    if c:
        old = "    return `<div class=\"mega-layout\">${overview}<div class=\"mega-grid\">${megaColumnOrder(sectionSlug).map(col).join('')}</div></div>`;\n"
        assert s.count(old) == 1, 'C: mega return'
        s = s.replace(old, c_js or C_JS)
        s = s.replace('<style id="bloomington-placeholders">', C_CSS + '<style id="bloomington-placeholders">')
        assert 'mega-c-layout' in s
    if name in ('a7', 'a8', 'a9', 'a10'):
        assert s.count(A7_ITEM_OLD) == 1, 'A7: side menu row'
        s = s.replace(A7_ITEM_OLD, A7_ITEM_NEW)
        for old, new in A7_JS_SWAPS:
            assert s.count(old) == 1, 'A7: menu cue ' + old[:40]
            s = s.replace(old, new)
    # Children only side menus always start from the top; they never scroll
    # to the page you are on (Jenn, 2026-11-30). A8/A9 handle this in their own swap.
    if not name.endswith('-gc') and name not in ('a8', 'a9', 'a10'):
        old = "    alignSidenavBack();\n    renderHeaderNav(slug);"
        assert s.count(old) == 1, 'menu starts from top'
        s = s.replace(old, "    alignSidenavBack();\n    sidenav.scrollTop = 0; /* Children only menu always starts from its top */\n    renderHeaderNav(slug);")
    if name in ('a8', 'a9', 'a10'):
        for old, new in A8_JS_SWAPS:
            assert s.count(old) == 1, 'A8: ' + old[:40]
            s = s.replace(old, new)
    if name in ('a9', 'a10'):
        for old, new in A9_JS_SWAPS:
            assert s.count(old) == 1, 'A9: ' + old[:40]
            s = s.replace(old, new)
    if extra_css:
        assert s.count('</body>') == 1
        s = s.replace('</body>', extra_css + '</body>')
    (DST/name).mkdir(parents=True, exist_ok=True)
    (DST/name/'index.html').write_text(s)
    return len(s)

for n in ['a6', 'a6-gc', 'b10', 'b10-gc', 'b11', 'b11-gc', 'b12', 'b12-gc', 'b13', 'b13-gc']:
    print(n, build(n))
print('a7', build('a7', 'a6', extra_css=A7_CSS))
print('a8', build('a8', 'a6', extra_css=A7_CSS + A8_CSS))
print('a9', build('a9', 'a6', extra_css=A7_CSS + A8_CSS + A9_CSS))
print('a10', build('a10', 'a6', extra_css=A7_CSS + A8_CSS + A9_CSS + A10_CSS))
print('c1', build('c1', 'b13', True)); print('c1-gc', build('c1-gc', 'b13-gc', True))
