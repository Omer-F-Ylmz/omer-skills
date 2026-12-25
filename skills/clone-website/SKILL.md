---
name: clone-website
description: Rebuild existing web pages as working local code, matching their real content, assets, responsive layout, and interactions. Use for website cloning, replication, or reverse engineering, including Framer sites and animated pages.
---

Rebuild the source pages as working, editable code in the current app. Match the source before adding design; screenshots, iframes and production bundles are references, never the implementation.

## Workflow

1. **Map.** Read project instructions, scripts and existing routes. Record source → local routes and the files each page owns. Follow app conventions; in this template: `src/app/`, `src/components/sites/<site>/`, `public/sites/<site>/`, `docs/research/<site>/`.
2. **Observe before building.**
   - At **both desktop and mobile widths**, scroll the whole page top to bottom, so lazy media loads and sticky/pinned scenes and reveals show themselves. Also check wider than the design, where max-width caps appear.
   - Only after that scroll pass, exercise each interaction one by one: menus, tabs, accordions, carousels, hover states, primary links. Capture alternate-state content and assets.
   - Label every change **scroll, click, hover or time**. A click imitation of a scroll-driven section is a different product.
   - Read declared values (computed styles, CSS variables, live library options) instead of inferring from one rendering; vary width, height, input and state to find what drives each change.
   - Save screenshots labeled viewport/scroll/state, one page brief (section order, typography, measurements, assets, interactions) and a source URL → local asset map.
3. **Build** fonts, page width, colors, assets, routes, page-wide behavior and shared components (every observed state) first, then sections with real text and assets. Prefer CSS for simple motion; use an animation library when the source behavior needs it. Link cloned routes locally; keep out-of-scope links on the source and disclose them. Visible controls must work. Run the project check after each integrated slice.
4. **Compare** at the same viewport, scroll position and state, after fonts, media and reveals settle; include mobile and wider than the design. Fix geometry, missing sections/layers, type/wrapping and asset crop, then spacing and motion; recheck. Compare animated regions in initial, active and settled states, plus reverse scroll. Test route navigation, mobile menu, tabs/accordions, carousel boundaries, media controls, runtime errors, missing assets, horizontal overflow and existing routes.
5. **Deliver** only after a successful production build **and** rendered comparison: preview/run instructions, route map, desktop/mobile comparisons, checks actually run, exact remaining gaps. Never call an unchecked result pixel-perfect.

## Traps

- Preserve source pathnames; query/fragment variants are usually states of one route.
- A first root clone may replace only the untouched template homepage. Resolve unrequested route collisions before replacing anything; extend existing layout/global styles, don't replace them.
- Different origins get separate apps unless the user wants them combined (then distinct route prefixes, scoped fonts/styles/layout).
- Escape literal URL segments containing `_`, `@`, brackets or parentheses with the framework's mechanism, then verify the requested URL.
- Drive the page with real wheel/touch/keyboard/pointer input; scripted scrolling bypasses smooth scrolling. Pinned scenes look like tabs if you click before scrolling.
- Use the files actually loaded (`currentSrc`, real font files, SVGs, video), not same-named substitutes. Check content type, dimensions and rendering: a `.png` URL may return AVIF, HTTP 200 an error page.
- Match the actual font before adjusting widths to fix wrapping. Inspect layered images/media before rebuilding a visual as HTML.
- When delegating, give shared files an owner first; give each builder screenshots, measurements/state notes, asset paths, destination files and a finish line.

## Read only when it applies

- Framer pages, sticky/reveal scenes, animated media: `references/framer-and-motion.md`
- Asset or font extraction fails, or you need the full measurement field list: `references/inspection-guide.md`
- Continuing an existing clone or naming collisions between sites: `## 1. Map the work` in `references/tam-metin.md`
