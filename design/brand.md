Ecosophia maps the thinkers of political ecology as one living tree: precursors in the roots, founding texts in the trunk, schools as branches, authors as leaves, and the mycelium underneath that carries influence between branches the tree itself would keep apart. Use this system for the website, the data visualisations and the 90-second video capsules.

## The idea

Ecosophy, not ecology. Ecology names a science of habitats; ecosophy (Næss, then Guattari) names a wisdom of dwelling that is at once environmental, social and mental. The brand takes that wider word as its name and its stance.

The tree and the mycelium hold each other in check. A tree is a genealogy: it orders, ranks and descends. Deleuze and Guattari opposed that arborescent model to the rhizome, which connects any point to any other. Ecosophia keeps both: the tree above ground gives newcomers a readable structure, the mycelium below ground shows that Bookchin read Kropotkin, that Gorz and Illich wrote in dialogue, that Ferdinand sets the slave ship against environmentalism's Noah's Ark. Never draw one without the other.

The mark nods to Næss's own "Ecosophy T", named after his mountain hut Tvergastein: a T-shaped crown above a ground line, mirrored by roots that end in three spores joined by threads.

## One hand, on the site and in the films

The site and Le Petit Herbier are one herbarium. Same paper, same ink, same hand.

- **One subject at a time.** A page or a shot shows one drawing, and leaves room around it. If a second one is needed, something else goes.
- **Watercolour and ink, cut out.** An object has a white paper margin, a soft contact shadow, and lies on a pale wash in the colour of the school (`Specimen.astro`, `public/herbier/`). It keeps its colours at night, like a sheet on a dark table.
- **Pencil, then colour.** Every author has a pencil portrait, lifted off its paper at build time (`scripts/build-portraits.mjs`) so that it lies on the page. An author turns to colour with a sheet in Le Petit Herbier (`data/herbier.yaml`).
- **Tape.** The gummed strip of the herbarium holds what has been added: the three grafted schools on the trunk, a specimen in a film. Nothing else.
- **No boxes.** Text sits on the paper. A frame is kept for one thing only, the dashed outline of simulated content.
- **Few words.** Names people know come first (authors, ideas, maps). The tree gives its names to the pages, not to every label.

New drawings come from the films' library (repository `le-petit-herbier`, `episodes/*/art/cut`), exported as WebP of 600 px at most.

## The ground line

Every page has one ground line: a full-width `ink` rule at `stroke-ground`. Above it sits what is visible: ideas, schools, authors. Below it sits what feeds them: influences, sources and method, on `humus-soft`. An author page reads top to bottom as leaf, ground, roots. The logo stands on the same line, and the p of Ecosophia roots below it.

- One ground line per page, never a decorative divider. Other separations use `line` hairlines.
- Content below ground is always evidence: who the author read, who answered them, and the citations behind every claim on the page.
- In video, the ground line is the first thing drawn and the last thing left on screen.

## The tree as architecture

Every metaphor is also a data entity, a view of the site and a token. Use these names everywhere: in the interface, in the database schema and in video scripts.

| Layer | Holds | Site view | Token | Glyph |
|---|---|---|---|---|
| Roots | Precursors, from Quesnay and the physiocrats to Thoreau, Reclus, Kropotkin, Podolinsky | Roots | `humus`, `humus-soft` | `root.svg` |
| Trunk | Founding texts, roughly 1962 to 1975 (Carson, Ellul, Illich, Gorz, Næss, Georgescu-Roegen, the Meadows report) | Trunk | `ink` | `trunk.svg` |
| Branches | Schools and currents (fourteen, and three grafts) | Tree | `branch-*` | `branch.svg` |
| Leaves | Authors | Author page | `paper-raised` | `leaf.svg` |
| Seeds | Concepts (wildness, metabolic rift, autonomy, conviviality, care, plantationocene) | Seed index | `moss-soft` | `seed.svg` |
| Mycelium | Influence, critique and dialogue between authors | Mycelium (graph) | `mycelium` | `hypha.svg` |
| Rings | Dates of life and publication | Rings (timeline) | `line` | `ring.svg` |
| Canopy | Positions on conceptual axes | Canopy (map of ideas) | `branch-*` | none |
| Terrain | Where authors lived and wrote | Terrain (geographic map) | `line`, `ink-muted` | none |
| Clearing | Simulated debates between author-agents on a news event or a political claim | Clearing | `lichen`, `lichen-ink` | `clearing.svg` |

The author is the primary entity: every view resolves to author leaves, and works and concepts hang from them.

## Voice

- Write in English, in sentence case, in the third person for authors and the second person for the reader. No emoji, no exclamation marks.
- Map, don't rank. Describe what an author argued and whom they answered; never award points. "Gorz shifts the question from how much we produce to who decides what is produced" is right; "Gorz brilliantly demolishes productivism" is not.
- Let authors speak in their own words, briefly and with a citation. Paraphrase everything else.
- Name disagreements plainly. The field is a quarrel, and the quarrel is the content.
- Keep numbers consistent within a sentence: all digits or all words ("eleven branches, four views", not "eleven branches, 4 views").
- Dates in `meta`: lifespans as 1912–2009, living authors as b. 1947, works as *Title* (1973). Cite as Author, *Title* (year), p. 12. Every author links its Wikidata QID.

## Colour

Build on `paper` and `paper-raised` with `ink` and `ink-muted` text. `moss` is the brand colour and the primary action, with `on-moss` for its labels and `moss-soft` for selected states. The palette stays earthy and matte: no gradients, no glows, no shadow except the contact shadow under a cut-out.

`humus` belongs to the Roots layer only. `mycelium` belongs to influence links only. `lichen` belongs to simulated content only, and is never decorative.

Seventeen branch colours, all natural pigments, identify the schools and the grafts. Each passes 4.5:1 as text on both grounds in both themes. So many hues cannot be told apart by colour alone, so a branch colour always travels with its name. In running interface that is a small leaf in the colour of the school, then the name; no pill, no capitals.

| Token | Pigment | School |
|---|---|---|
| `branch-ecosophy` | moss | Ecosophy proper (alias of `moss`) |
| `branch-deep-ecology` | fir | Deep ecology and environmental ethics |
| `branch-social-ecology` | rust | Social ecology and libertarian municipalism |
| `branch-ecosocialism` | madder | Ecosocialism and eco-Marxism |
| `branch-degrowth` | ochre | Degrowth and bioeconomics |
| `branch-ecofeminism` | heather | Ecofeminism |
| `branch-political-ecology` | slate | Political ecology as a discipline (geography, anthropology) |
| `branch-decolonial` | indigo | Decolonial ecology and environmental justice |
| `branch-anthropocene` | lagoon | Anthropocene, Gaia and new materialisms |
| `branch-technocritique` | olive | Technocritique and eco-anarchism |
| `branch-queer-ecology` | orchid | Queer ecology |
| `branch-counterpoint` | basalt | Counterpoints (ecomodernism, green growth), grafted for debate, never a branch of the field |

An author with several affiliations takes the colour of the branch they are best known in and lists the others as chips. School boundaries are editorial; say so on the methodology page.

Two themes ship: Day (linen paper, bark ink) and Night forest (deep green-black paper, cream ink). Video defaults to Night forest.

## Type

- Set names, titles and headings in Fraunces (`display`, `title`, `heading`). Set verbatim quotes in `quote`, Fraunces italic, and nothing else in italic serif.
- Set interface and reading text in Instrument Sans (`lede`, `body`, `label`), in sentence case everywhere: no uppercase labels, no wide tracking. Weights 400 and 500, 600 for names.
- Set dates and captions in Instrument Sans with tabular figures. IBM Plex Mono is for code, run transcripts and the axis of a chart.
- Cite sources with footnote calls (¹ ²) that lead to the list at the foot of the page.
- Load all three from Google Fonts.

## Logo

The logo is the rooted wordmark: "Ecosophia" in a warm serif on its ground line, the p running through the line into a branching root system whose tips turn moss, and veined moss leaves on the E, the h and the a. It was drawn with Gemini (`design/logo-concepts/v2/1-refined.png`, from the first-round concept 4), vectorised in two inks, bark and moss, and installed with `scripts/brand-install.mjs`. The E mark comes from the same round. The hand-drawn first version is kept in `design/previous-logo/`. The site shows the whole family at `/en/brand/`.

| File | Use |
|---|---|
| `ecosophia-logo.svg` | Primary, on `paper`: bark ink, moss sprouts and threads |
| `ecosophia-logo-night.svg` | Primary on Night forest: cream ink, light moss |
| `ecosophia-logo-mono-bark.svg`, `-mono-cream.svg`, `-mono-moss.svg` | One ink, for print, engraving, stamps, embroidery |
| `ecosophia-e-mark.svg`, `-e-mark-night.svg`, `-e-mark-mono.svg` | The E mark: the E on its ground line, a sprout, three roots |
| `ecosophia-app-icon.svg`, `-moss.svg`, `-night.svg`, `-512.png` | The E mark on a square tile with rounded corners |
| `/favicon.svg`, `/apple-touch-icon.png` | Browser and home-screen icons (the favicon follows the system theme) |
| `../social/<lang>/*.jpg` | 1200 × 630 cards shown when a page is shared: the site, Le Petit Herbier, and one per sheet (`scripts/social-cards.mjs`) |

- Use the wordmark from 120 px wide. Below that, use the E mark; below 24 px the roots disappear, which is accepted.
- Clear space: one x-height on every side, roots included.
- Colours: bark, cream and moss only. Sprouts and threads are always moss (or the single ink in the mono versions). Never tilt, stretch, outline, shadow or reset the letters in another face.
- In the site header the ground line of the logo sits on the header's bottom rule, so the roots hang below it into the page.
- The previous lockup (tree mark beside the wordmark) is kept in `design/previous-logo/` for reference and is no longer used.

## Shape, space and line

- The leaf cut (round only the top-right and bottom-left corners, `radius-leaf`) is for the paper under a pencil portrait at night and the name card of the films, never for buttons or inputs.
- Buttons, inputs and the simulated frame take `radius-md`. One solid button per view; the second action is a link.
- Space on the `space-*` steps. Sections sit 72 to 88 px apart: separate with space before you separate with a line.
- Lines carry meaning in the graph. Use `stroke-thread` for mycelium links, `stroke-branch` for branch lines and stance bars, `stroke-glyph` for glyphs.
- Focus ring: 2px solid `moss`, 2px offset, on every interactive element.

## The tree of the home page

Grown from the corpus by `src/lib/tree.mjs`. Every author is a leaf with a place in the crown, next to the others of the same school, and the wood grows from the trunk until it reaches them all. Schools therefore share their limbs, as they share their readings, and their washes run into each other, wet in wet: no border is drawn between them. The grafts are bound to the trunk with tape, and the roots grow towards the precursors.

The tree is a light watercolour, not a cut-out: fine twigs, no white margin, thin outlines in the pigment of the leaf. Never go back to straight lines and boxes. A diagram says hierarchy, and the tree is there to say growth.

## Graph grammar

- Layout: a ring. Precursors at the bottom, under the ground; then the trunk, the branches in the order of the tree, and the grafted counterpoints, each group on its own coloured arc and its authors in order of birth. Threads curve towards the centre, more deeply the further apart their ends are.

- Node = author leaf, a circle filled with its branch colour, area proportional to the number of incoming influence links. Precursors use `humus`.
- Edge = hypha, drawn in `mycelium` at `stroke-thread`. Solid with an arrow for "influenced", a row of small crosses for "critiqued", dotted with an arrow at both ends for "in dialogue with". Each edge stores its source (Wikidata property or a cited passage).
- Never colour edges by branch: the mycelium belongs to no one.

## Canopy axes

The Canopy view places authors on three axes, each scored from 0 to 100 and each backed by at least one cited passage. Plot two at a time and filter on the third.

| Axis | 0 | 100 |
|---|---|---|
| Standing of nature | Anthropocentric: nature matters for humans | Ecocentric: nature matters in itself |
| Path of change | Reform within existing institutions | Rupture with them |
| Seat of power | The state and its plans | The commune and autonomy |

An author with no sourced passage on an axis shows as a hollow marker at the school's median, never as a filled one.

## Sourced and simulated

Two kinds of words appear on Ecosophia and they must never be confused.

- Sourced: a verbatim quote or a paraphrase of a published text. Mark it with the `SourcedQuote` component: `moss` label "Sourced", Fraunces italic, citation in `meta`.
- Simulated: anything said by an author-agent in the Clearing. Mark it with the `SimulatedVoice` component: dashed `lichen-ink` outline at `stroke-thread`, `lichen` label "Simulated", the run id and the date. Never set a simulated statement in `quote`, never put it in quotation marks, never attribute it with "said".
- In video, a simulated line keeps the lichen label on screen for its whole duration.

## Video capsules

One author, 90 seconds, Night forest theme, 16:9 at 1920×1080 and 9:16 at 1080×1920, safe margin `space-16`.

1. Hook (0–8 s): one question the author answered, set in `title`.
2. Roots (8–20 s): two or three influences, drawn as hyphae arriving on the leaf.
3. Three seeds (20–65 s): the key ideas, one concept per beat, each with a sourced line.
4. Branch (65–80 s): the school, its colour and one contemporary who disagrees.
5. Today (80–90 s): end card with the rooted lockup, the author's QID and the URL; a simulated reaction to a current claim only if labelled Simulated.

Name cards use `CapsuleLowerThird`. Titles never cover a face or a map node.

## Motion

- Things grow; they never fly in. Lines draw outward from the ground line in 600 ms, ease-out. A leaf appears in 240 ms once its branch has arrived.
- A hypha draws from the author who influenced to the author who received: direction is meaning.
- No bounce, no parallax, no spin. With reduced motion, show the final state.

## Portraits

- Portraits are pencil drawings generated by an image model (`scripts/portraits.mjs`), one style for all: graphite on `paper`, head and shoulders, plain background. Label each one in `meta` as a generated drawing, not a photograph.
- Treat every portrait the same way: 3:2 crop, greyscale, levels, then the line lifted off its paper and laid on a wash in the colour of the school.
- No portrait (not drawn yet, declined by the model, or withdrawn with `portrait: false`): one of the two leaf drawings drawn in the same style, never a silhouette or an empty face.

## Taglines

- Descriptive, the default: "Roots, branches and mycelium of political ecology."
- Manifesto, for the about page and video intros: "Ecology is a science. Ecosophy is a way of dwelling."
- Product, for social posts: "Who read whom, and what they disagreed on."

## Iconography

Glyphs and branch emblems are drawn with Gemini as sheets of twelve, so the style holds across a set (`design/icon-concepts/`, jobs in `design/gemini-jobs/`), then vectorised in bark and moss by `scripts/brand-install.mjs` into `public/glyphs`. Two levels: detailed drawings for headers and the brand page, and a bolder set (`public/glyphs/branches/small/`) used below 40 px. When inlined, bark becomes `currentColor` and moss `var(--moss)`, so they follow the theme.

**The objects of the schools** let a reader tell them apart without relying on colour. They are painted like the films, and most were made for them: technocritique the bicycle, degrowth the hourglass, social ecology the shared table, ecosocialism the factory, deep ecology the fox, ecosophy the hut of Næss, Anthropocene the Earth, political ecology the mined mountain, decolonial the cup of coffee, ecofeminism the pomegranate, queer ecology the tide pool, green democracy the lectern, collapse the cracked riverbed, animal ethics the hen, ecomodernists the reactor, market liberals the scales, conservatives the house. An object is always shown with the name of its school. The engraved emblems of November 2026 stay in `public/glyphs/branches/` for print and one-ink use. No third-party icon set, no emoji.

## Don't

- Don't draw the tree without the mycelium, or rank branches by height.
- Don't use green as a moral colour ("good ecology"): `moss` is a brand colour, not a verdict.
- Don't show a branch colour without its name.
- Don't let a simulated line look like a quote.
- Don't use stock photos of forests or melting ice.
- Don't use the ground line twice on a page.
