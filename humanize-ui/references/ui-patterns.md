# UI patterns: Tell and Fix

Condensed from anti-slop (MIT). One pattern alone can be fine if it serves a purpose (unless a
Hard Gate rule forbids it). Many together with no reason is what makes a UI look generated.

## Color and surface

| Pattern | Tell | Fix |
|---|---|---|
| Default gradient (R-01) | blue→purple, blue→cyan, purple→pink, full-page glow, radial orbs behind the hero | palette from `DESIGN.md` or the product; a gradient only to separate hierarchy levels, reason written |
| Glass everywhere (R-10) | blur on navbar, cards, modals, sidebar together | glass on the 1–2 surfaces that need attention |
| Pills everywhere (R-11) | buttons, inputs, cards, badges, modals all fully rounded | a small radius scale used on purpose |
| Floating page (R-12) | large shadow on every component | most things flat; shadow marks real elevation |
| Glow everywhere (R-13) | glow on cards, buttons, icons, badges, borders | 1–2 focus accents |
| Background grid (R-07) | graph paper, dot grid, blueprint lines behind content | a real identity motif or nothing |
| Dark for no reason (R-21) | dark because it "looks tech" | theme from audience and product, or a working toggle |
| Too many colors (R-29) | 5–7 colors, no system | 2–3 core + 1 accent |
| Accent everywhere | one accent on buttons, icons, links, lines, glows | the accent only at the key moment |
| Sterile default | white, thin grey borders, small radius, generic font, no identity | a direction problem: get direction, raise the dials |

## Layout and components (landing pages)

| Pattern | Tell | Fix |
|---|---|---|
| Template order (R-05) | hero, subtitle, 2 CTAs, screenshot, feature grid, testimonials, FAQ, CTA, footer | sections and order follow the product's story |
| Copy-paste cards (R-14) | identical cards with an icon each | flagship feature full width, others a list |
| Bento grid (R-05) | mosaic of mixed-size cards as the default section | only when the content really has mixed sizes |
| Uniform spacing | the same padding and gaps everywhere | a spacing scale, levels used to separate and connect |
| 3-step "How it works" | round icon + 1, 2, 3 | the real process, any number of steps |
| "Trusted by" bar (R-18, R-36) | generic logos under the hero | real, verifiable logos or none |
| "Most popular" tier | middle of three tiers highlighted | as many tiers as exist; highlight with a written reason or none |
| Demo without a product (R-38) | product never shown working, no Terms or Privacy | show it working or say it is not shipped; signups need Terms and Privacy |
| 4-column footer | Product / Company / Resources / Legal | links the site actually has |
| Same section shape | centered title + subtitle + card grid every time | vary composition per the RHYTHM dial |
| Alternating background only | the only variation is flipping background color | real composition changes |

## Decoration

| Pattern | Tell | Fix |
|---|---|---|
| AI icons (R-04) | sparkle, star, magic, lightning, diamond, cube, robot, orb | a relevant icon or none |
| One-library look (R-04) | every icon thin-stroke rounded (Lucide-style) | icon set chosen for the product's character |
| Emoji decoration | 🚀 in headlines, ✅ on bullets, 🔥 on CTAs | remove; a relevant icon or no mark |
| Arrows on every button (R-08) | `→` / `↗` as decoration | only where a direction cue helps |
| Left color stripe | thin colored bar on cards or rows | only when it marks real state |
| AI capsule badge (R-09) | pill + thin border + glow + dot + uppercase "AI Powered" | a real status label, never the full combo |
| Eyebrow pill above H1 (R-09) | small pill repeating what the headline says | cut it, fold real info into the headline |
| Decorative status dot | glowing, pulsing dot that marks nothing | a dot only for real state, no glow, no endless pulse |
| AI typography (R-06) | giant monospace headings, "HOW IT WORKS" wide-tracked | typeface from brand character, reason written |
| Fake terminal | traffic-light window with typed commands as hero | a real screenshot of the real product |
| Stock illustrations (R-22) | Undraw, Storyset, 3D blobs | product screenshots or nothing |
| Skeleton as product shot | grey bars standing in for the product | a real screenshot |

## Structure and content

| Pattern | Tell | Fix |
|---|---|---|
| Dead navigation (R-24) | links to sections that do not exist | real destinations only |
| Dead controls (R-26) | buttons, dropdowns, forms that do nothing | real behavior or remove |
| Template sections (C-3) | a section because "every landing page has one" | cut it |
| Generic CTA (R-15) | Get Started, Learn More, Try Now | name the action |
| Buzzwords (R-16) | Seamless, Revolutionary, AI Powered | specific benefit with evidence |
| Fake stats (R-17) | 10K+ users, 99.9% uptime, 120+ countries | real sourced numbers or none |
| Generic FAQ (R-28) | "Is my data secure?", "Can I cancel anytime?" | real questions or no FAQ |

## App and dashboard

| Pattern | Tell | Fix |
|---|---|---|
| Default dashboard shell | sidebar, top bar, 4 stat cards, a chart, a table, whatever the app does | name the screen's job and the one decision made there; build around it |
| Scaffold sidebar | flat list of 8+ rows, active is a faint tint, no hover, collapse clips labels, gone on mobile | group with labels, mark current by shape/weight too, real collapse with `aria-expanded`, icon-only items keep names, mobile sheet with trigger, Escape, focus return, skeleton rows while loading |
| Invented stat cards (R-17, R-38) | 12,483 / 94.2% / $48.2K with "+12% this week" | real numbers or none; deltas only with a real, named period; prototype values labelled |
| Filler activity feed (R-18) | "Sarah Chen updated a document, 2 hours ago" | real events or an honest empty state |
| Chart without a question | "Overview" donut placed to fill space | title states the question ("Failed jobs per hour, last 24h"); a sentence if that answers better; segments 3:1 contrast |
| Generic table columns | Name, Status, Date, Actions + three-dot menu | columns for the decision made in this table; menu holds only real actions |
| Filler data (R-23, R-38) | John Doe, johndoe@example.com, "Let's build something" | empty, or honest placeholders (Your Name, email@example.com, `[REAL DATA]`) |
| Placeholder states (R-27) | "No data available", a bare spinner | empty says why and the one action that fills it; loading says what; error says what failed and what next; first run, filtered-empty and no-permission differ |

## Motion (R-19)

| Pattern | Tell | Fix |
|---|---|---|
| Endless loops | elements pulse, bounce, float forever with no trigger | motion only for a written purpose; none at MOTION 1 |
| Stacked template animations | fade up + fade in + float + scale + bounce on everything | one element speaks, the rest stay calm; respect `prefers-reduced-motion` |

## Performance (R-40)

| Pattern | Tell | Fix |
|---|---|---|
| Unsized media | `<img>`, `<video>`, `<iframe>` with no size; banners pushing content down | `width`/`height` or `aspect-ratio`; reserve space; overlay banners |
| Lazy hero | largest above-fold image lazy, CSS background or injected by JS | `<img>` in HTML, `fetchpriority="high"`, lazy only below the fold |
| Blocking third-party script | sync analytics, chat, tag manager in `<head>` | `defer`/`async` or load on interaction |

## Mobile (R-03)

| Pattern | Tell | Fix |
|---|---|---|
| Squeezed desktop | one layout for every width | a distinct mobile state |
| Device breakpoints | 375/414/768 because "iPhone size" | break where the content breaks |
| Two-state layout | phone stack and wide grid, nothing between | states across the whole width range |
| Desktop-sized everything | desktop padding, hero heights, fixed px type on phones | a mobile scale (`clamp()`, smaller spacing) |
| `100vh` sections | hero fills the phone, hides everything | content height, `svh`/`dvh` when needed |
| Columns that do not collapse | side-by-side columns on a phone, fixed px grid tracks | stack, `minmax()`/`auto-fit` |
| Horizontal scroll leak | wide table, code block, long string | scroll wrapper for tables/code, `overflow-wrap: anywhere` |
| `overflow: hidden` clipping | text or controls cut off at narrow widths | let content fit instead |
| Small or crowded targets | under 44×44 px, no gap between | 44 px minimum with spacing |
| Hover-only | menus and tooltips that need a mouse | a tap equivalent with visible feedback |
| Desktop nav on mobile | link row wraps or overflows | menu or bottom nav, labelled trigger |
| Bottom nav or sticky header eats content | covers last items, takes a big slice | padding for the bar, safe areas, compact height |
