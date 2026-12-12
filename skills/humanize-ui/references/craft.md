# Craft: process, calibration, details

Distilled from frontend-design (anthropics/skills, Apache-2.0), impeccable craft floor
(pbakaus/impeccable, Apache-2.0), Web Interface Guidelines (vercel-labs, MIT) and
review-animations (emilkowalski/skills, MIT). See `NOTICE.md` in the skill folder.

## Mode of the surface

Pick from the surface, not the product. Ambition scales with it.

| Mode | The visitor… | Ambition shows as |
|---|---|---|
| Persuade | decides and acts (landing, pricing) | a bold, specific point of view |
| Operate | completes a task (app, dashboard, tool) | precision, restraint, familiar patterns |
| Read | understands something (docs, articles) | structure for comprehension |
| Experience | is inside the work (portfolio, gallery) | the artifact leads, chrome recedes |

Refinement keeps the current identity, copy and behavior; redesign treats the old look as evidence
and replaces it. Never polish a look you are replacing. Ask before replacing factual copy or adding claims.

## Two-pass process

1. Ground it: name the subject, the audience and the page's one job (propose them if the brief does
   not say, and confirm). Distinct choices come from the subject's world, materials and vernacular.
2. Plan a compact token system: 4–6 named hex colors; typefaces and their roles (one or two
   families, clearly distinct); a layout concept in one sentence plus an ASCII wireframe, with
   alignment; 2–3 principles that make this page unique.
3. Review the plan against the brief: anything you would also produce for a similar prompt is a
   default; revise it and say what changed. Only then write code.
4. Build, then look at the rendered result (screenshots at shipped sizes when the environment allows),
   fix what one look shows, look again. Before leaving: remove one accessory.

Spend boldness in one place: one memorable element, everything around it quiet.

## Calibration: what generated UI clusters around

Legitimate for some briefs, but defaults when nobody chose them. If the brief leaves an axis free,
do not spend it on these:

1. warm cream background (~`#F4F1EA`) + high-contrast serif display + terracotta accent (~`#D97757`);
2. near-black background with one acid-green or vermilion accent;
3. broadsheet look: hairline rules, zero radius, dense newspaper columns;
4. SaaS card kit: identical rounded cards, one radius everywhere, the same soft grey shadow
   (`rgba(0,0,0,.1)`), gradient washes as decoration;
5. template chrome: tracked ALL-CAPS eyebrow over every heading, meta strings joined by middle
   dots (`A · B · C`), `WORD — fragment` labels, tinted near-black (`#0B0B0B`, `#111`) for black,
   monospace for small data labels, `→` appended to links and buttons.

Also flagged by default: one word in the headline accented by color, italic or weight; gradient
text; numbered markers (`01 / 02 / 03`) on content that is not a sequence; nested cards; the
hero-metric block (big number, small label, supporting stats, accent); a bar down one side of a
rounded box; zero-offset colored halos posing as shadows; hard offset shadows outside a deliberate
neobrutalist look; emoji or Unicode glyphs as icons; modals for tasks that need no interruption;
light or dark chosen by product category instead of the real use scene.

## Quality floor (build it without announcing it)

- Contrast: body and placeholder ≥ 4.5:1, large text ≥ 3:1. Secondary text on a colored surface is
  tinted from that hue, never plain grey.
- Spacing: tight inside groups, generous between them; more space above a heading than below.
- Type: body measure 65–75ch (under 80); a clear scale and weight steps; `text-wrap: balance` on
  headings; `font-variant-numeric: tabular-nums` for number columns; serif body gets more line height.
- Browser surfaces: style text selection, caret, scrollbars, focus rings and underline offset from
  the palette. Dark themes set `color-scheme: dark` and a matching `<meta name="theme-color">`.
- Content: containers survive very short and very long text (`min-width: 0` on flex children,
  truncation or wrapping); empty strings and arrays never render broken UI.
- Typography marks: `…` not `...`; curly quotes “ ” and ‘ ’, not straight `"` `'`;
  loading labels end with `…` ("Saving…"); non-breaking space in `10 MB`, `⌘ K`.
- Locale: dates and numbers through `Intl.DateTimeFormat` / `Intl.NumberFormat`; brand names and
  code tokens `translate="no"`.

## Forms and interaction

- Inputs have a visible label, a meaningful `name`, `autocomplete`, the right `type` and `inputmode`.
- Never block paste. Spellcheck off for emails, codes, usernames.
- Submit stays enabled until the request starts, then shows progress. Errors sit next to the field;
  focus the first error on submit. Async messages use `aria-live="polite"`.
- Placeholders show an example pattern and end with `…`.
- Warn before leaving with unsaved changes. Destructive actions get a confirmation or an undo window.
- URL holds the state worth sharing: filters, tabs, pagination, open panels. Links are real `<a>`
  so Cmd/Ctrl-click and middle-click work.
- Touch: `touch-action: manipulation`; `overscroll-behavior: contain` in modals, drawers, sheets;
  full-bleed layouts respect `env(safe-area-inset-*)`; gestures have tap and keyboard alternatives;
  `autoFocus` only for a single primary input on desktop.
- Sticky headers and footers never cover the focused element; anchors get `scroll-margin-top`.
- A skip link to the main content.

## Copy inside the UI

- Write from the user's side: "notifications", not "webhook config".
- A CTA says what happens ("Save changes", not "Submit"), and the action keeps its name through the
  flow: the "Publish" button produces a "Published" toast.
- Errors name the problem and the fix, without apologizing or being vague. An empty screen invites
  the next action.
- Sentence case for headings and buttons, never Title Case.
- Numerals for counts ("8 deployments"); second person; active voice; each text element does one job.
- Plain writing for any prose: cut filler and AI vocabulary, one idea per sentence, active voice,
  a number instead of an adverb (the `humanize` skill's report-style C3 has the full list).

## Motion standards

Every animation answers "why does this move?": spatial continuity, state change, feedback,
explanation, or avoiding a jarring change. "It looks cool" on a frequent element is a block.

- Frequency: keyboard-triggered and 100+/day actions get no animation; tens per day get less;
  rare or first-time moments may delight.
- Easing: entering and exiting UI uses ease-out or a strong custom cubic-bezier; never `ease-in` on UI.
- Duration: UI under 300 ms; modals, drawers, sheets and toasts may run longer.
- Origin: popovers, dropdowns and tooltips scale from their trigger (`transform-origin`); never from
  `scale(0)`, start at `scale(0.95)` with opacity. Modals stay centered.
- Interruptible: toggles, toasts and drags use transitions or springs that retarget, not keyframes
  that restart.
- Properties: `transform` and `opacity` (plus `clip-path`, measured accordion height); never
  `transition: all`; no animating width, height, margin, padding, top or left.
- Accessibility: under `prefers-reduced-motion` keep opacity and color, drop movement; gate hover
  motion behind `@media (hover: hover) and (pointer: fine)`.
- Asymmetry: deliberate actions (press, hold, destructive confirm) move slower; system responses snap.
- One orchestrated moment beats a fade-and-slide-up on every section.

Fix ladder: delete it → reduce it → fix easing → fix origin → make it interruptible → move it to
transform/opacity → asymmetric timing → polish → accessibility and cohesion.
