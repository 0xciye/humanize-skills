# Rules and delivery gate

Condensed from anti-slop (MIT). Three tiers: **Hard Gate** is absolute; **Purpose-Gate** allows
the technique only with a written reason; **Quality Locks** keep the result consistent.

## Craftsmanship (C-1…C-5)

- C-1 Intentionality: every visual and copy decision has a reason you can say.
- C-2 Functional completeness: every interactive element works, or it does not exist.
- C-3 Content-driven composition: a section exists because the content needs it.
- C-4 Resilience: holds up in every state, theme, breakpoint, and keyboard-only.
- C-5 Evidence over claims: anything shown as fact is real and verifiable, or not shown.

## Hard Gate

| Rule | Requirement |
|---|---|
| R-02 | No em dash `—` in UI text; use comma, period, colon or parentheses. A user's own sample with em dashes: name it, ask. |
| R-03 | Mobile designed, not squeezed: no horizontal overflow, text stays in its box, cards do not collide or clip, nav usable, targets ≥ 44 px, spacing scaled per breakpoint. |
| R-17 | No number or statistic without a real source. No data, no number. |
| R-18 | No invented testimonials (AI avatars, random names or titles). No real ones, no section. |
| R-23 | Ask before creating logo/icon, avatars or team photos, stats, testimonial identities, nav structure. Cannot ask: `[LOGO]` or product name as text, initials avatar, `[REAL DATA]`. Never disguise a placeholder as final. |
| R-24 | Every nav item has a real destination; unbuilt features are left out or marked "Coming soon". |
| R-25 | WCAG AA: 4.5:1 normal text, 3:1 large (≥ 18.66 px bold or 24 px). Check across the whole gradient or photo behind text. No grey on grey. |
| R-26 | Every control has real behavior: anchor to an existing section, a dialog that opens and closes with Escape, a toggle, `mailto:` or a real URL, a form with visible feedback. Otherwise remove it, or `// TODO` plus visible "Coming soon". |
| R-27 | Every data view has empty, loading and error states. |
| R-28 | FAQ only with questions real users of this product ask. |
| R-32 | Tab/Shift+Tab in visual order, Enter/Space activate, Escape closes dialogs, visible focus. No `outline: none` without a better replacement. |
| R-33 | No feature added by a script that rewrites source or CSS with string replacement. |
| R-34 | Every theme shipped works fully; check contrast and components in each. |
| R-35 | Run or build it, check the console, click every control and watch the result, at every theme and mobile width. Report the click-through element by element. Cannot run: say so, verify by reading. |
| R-36 | No invented security, compliance or performance claims ("SOC 2", "ISO 27001", "300% faster"). |
| R-37 | Direction first (`DESIGN.md`, brand guide). None: ask, or label "draft without direction" with dials 1/1/1. Direction asks for a flagged pattern: name it, ask, record. |
| R-38 | Every claim, feature, person, nav item is real or an explicitly labelled placeholder. |
| R-39 | `cursor: pointer` on enabled controls (`not-allowed` when disabled); actions are `<button>`, navigation is `<a href>`, no clickable `div`/`span`; accessible names (icon buttons get `aria-label`, icon `aria-hidden`); every image `alt` (empty when decorative); visible `<label>` on fields; hover, active, disabled states not by color alone; motion stops under `prefers-reduced-motion`, anything moving > 5 s can be paused; no ARIA that contradicts the native role. Whole documents: `<html lang>`, unique `<title>`, landmarks, one `h1`, no skipped levels, no `user-scalable=no` or `maximum-scale=1`. |
| R-40 | `<img>`, `<video>`, `<iframe>` have `width`/`height` or `aspect-ratio`; space reserved for late content; hero image is an `<img>` in the HTML, not lazy, `fetchpriority="high"`; no render-blocking third-party script in `<head>`; never report an unmeasured Lighthouse or Web Vitals number. |

## Purpose-Gate (allowed with a written reason)

| Rule | Flagged as default | Allowed when |
|---|---|---|
| R-01 | Blue-purple, blue-cyan, purple-pink gradients, rainbow, purple-and-black, neon or pastel palettes, radial orbs, glow backgrounds | brand identity or a stated hierarchy goal |
| R-04 | Sparkle, star, magic, lightning, diamond, orb, robot icons; one-library look (Lucide-style) | the icon is relevant and the relevance is written; else no icon |
| R-06 | Giant monospace for "tech" look, wide-tracked uppercase labels, default fonts (Inter, Geist, Space Grotesk, Geist Mono, JetBrains Mono, Fira Code) | brand character reason written |
| R-07 | Grid, blueprint, graph paper, dot backgrounds | supports a real identity |
| R-08 | `→`/`↗` on nearly every button | the one action that needs a direction cue |
| R-09 | "AI Powered", "Beta", "New" capsules; capsule + thin border + glow + dot + uppercase; eyebrow pill above the H1 | a real status or label |
| R-10 | Glass on navbar, cards, modals and sidebar together | 1–2 elements |
| R-12 | Big shadow on every component | elevation markers only |
| R-13 | Glow on cards, buttons, badges, icons, background, borders | 1–2 focus elements |
| R-14 | Identical feature cards | variation follows content hierarchy |
| R-19 | Fade up + float + scale + bounce everywhere, endless loops | a UX purpose that matches the MOTION dial |
| R-22 | Undraw, Storyset, 3D blob characters | direct link to the product |

## Quality Locks

- R-05 no template layouts (hero + 3 cards, hero + fake stats), "How it works" always 3 steps,
  default bento grid, fake terminal hero, pricing always 3 columns, "Trusted by" logo bar, 4-column
  footer, identical section composition. Structure follows the product's content and the RHYTHM dial.
- R-11 a small set of radii from the design system; not everything pill-shaped.
- R-15 CTAs name the action ("Create free account"), not "Get Started", "Learn More", "Try Now",
  "Explore", "Discover".
- R-16 no "AI Powered", "Next Generation", "Revolutionary", "Seamless", "Cutting Edge",
  "Intelligent", "Ultimate", "Powerful", "Effortless". Specific benefits, evidence.
- R-20 a real identity: palette, font with a reason, composition, clear hierarchy.
- R-21 theme from brand, product and audience; no strong reason means a working light/dark toggle, built now.
- R-29 2–3 core colors + 1 accent; neutrals do not count.
- R-30 no overall clone of Linear, Vercel, Stripe, Notion, Apple unless asked.
- R-31 one-line reason for every major choice: color, layout, type, spacing, cards, icon, illustration.

## Liveliness

| Dial | 1 calm | 2 balanced | 3 bold |
|---|---|---|---|
| ENERGY | quiet, plain | confident | loud, expressive |
| RHYTHM | uniform grid | consistent with breaks | asymmetric, mixed |
| MOTION | hover states only | transitions, scroll reveal | parallax, choreography |

Levers: one focal point per screen; hierarchical contrast in size, weight, color; whitespace as
structure; one deliberate accent; one identity motif repeated.

Design Read: direction exists, infer the dials. Direction is ambiguous, ask exactly one deciding
question. No direction and cannot ask, "draft without direction", 1/1/1.

## Delivery gate

Report PASS/FAIL with concrete evidence. Full report (every item below) for a new page, screen,
app shell, redesign or full audit. Scoped report for a bounded edit: every rule the edit touches
(a color change still touches R-25, R-39; a copy edit R-02, R-15, R-16, R-36, R-38; an interaction
R-26, R-35), then one line for untouched blocks.

1. Hard Gate, all must be no: em dash; mobile overflow/clipping; unsourced stats; invented
   testimonials; assets made without asking or a placeholder; dead nav; contrast below AA; dead
   controls; missing empty/loading/error; generic FAQ; keyboard or focus broken; patch scripts;
   a broken theme; not run or no recorded click-through; invented claims; no direction and no
   draft label; fabricated realistic content; R-39 gaps; R-40 gaps or unmeasured numbers.
2. Purpose-Gate, all must be no: any R-01, R-04, R-06–R-10, R-12–R-14, R-19, R-22 technique used
   as a default with no written reason, or over its dose cap.
3. Liveliness, all must be yes: dials declared; output matches them; one focal point per screen;
   structural whitespace; one deliberate accent; an identity motif; Design Read declared first.
4. Craftsmanship and locks, all must be no: a decision justified only by "AI default" (C-1); a
   dead control (C-2); a template-only section (C-3); breaks in a state, theme, width or without a
   mouse (C-4); fabricated content (C-5); R-05, R-11, R-15, R-16, R-20, R-21, R-29, R-30, R-31 broken.

Any FAIL: fix, re-run, then deliver. A report with a FAIL is never shipped.

## Optional web baseline (production-ready requests)

`<!doctype html>`, `<meta charset="utf-8">` first, viewport `width=device-width, initial-scale=1`,
no duplicate `id`; no `document.write`, sync XHR or `unload`; passive scroll/touch listeners;
HTTPS only; `rel="noopener noreferrer"` on new-tab links; no secrets in client code; `textContent`
or a sanitizer instead of `innerHTML`/`eval` on untrusted input; SRI on third-party CDN files;
permission prompts only after a user action.
