# Design system

The rules every screen follows. Read this before you add or change a page. The
values live in `src/design/tokens.css`; this file says what they are for.

## The idea

- **Product.** A watch desk: it listens to public talk about AI assistants, and an
  analyst turns it into a decision for a product team.
- **Character.** Attentive, factual, a little dry.
- **World.** A press-cuttings bureau: printed cuttings, black ink, white paper, and
  one yellow highlighter.
- **Rich moments.** Two only: the timeline of mentions and the reply network.
- **Signature.** The highlighter. A yellow stroke behind a word means "the watch
  noticed this". See below.

The screens are shown on a projector in a classroom. Text is large, contrast is high,
and nothing important depends on a hover.

## Colour

Everything except data is ink on paper: neutral greys, almost no hue.

| Token (Tailwind name) | Light | Dark | Use |
|---|---|---|---|
| `canvas` | `#f6f6f5` | `#141413` | Background of the page |
| `surface` | `#ffffff` | `#1b1b1a` | Side bar, inputs, a sheet lying on the canvas |
| `raised` | `#ececea` | `#282827` | Selected row, hover, track of a bar |
| `line` | ink at 10 % | ink at 12 % | Hairlines |
| `line-strong` | ink at 50 % | ink at 45 % | Border of an input, axis of a chart. 3:1 on the canvas |
| `ink` | `#1a1a18` | `#ededea` | Main text, main button, single-series bars |
| `ink-secondary` | `#52524e` | `#b0b0ab` | Explanations |
| `ink-muted` | `#686863` | `#92928d` | Dates, captions, axis labels, icons |
| `highlight` | `#ffe14d` | `#f2d03b` | The highlighter, always under `on-highlight` text |
| `on-highlight` | `#1a1a18` | `#1a1a18` | Text on the highlighter, in both themes |
| `positive` | `#1b5fae` | `#2a74c2` | Tone, never decoration. 4.5:1 under white text |
| `neutral-tone` | `#c9cdd3` | `#4b525d` | Tone |
| `negative` | `#c8402f` | `#cb4540` | Tone, and error messages. 4.5:1 under white text |
| `brand-1` … `brand-8` | see below | see below | One per watched brand |

Brands, in the order of the watch sheet. The order keeps neighbours different for
colour-blind people: do not change it.

- Light: `#257de0 #f47230 #00b894 #f2a600 #ee7fac #008a17 #6a4ce2 #ec4647`
- Dark: `#338ced #e76624 #00a888 #d28e05 #e24d8b #0aac23 #9887ef #eb6263`

Rules:

1. A brand has the same colour on every page (`useBrandColours`). A ninth brand is
   grey: using a colour twice would lie.
2. Tones never use green against red. Negative is red, neutral grey, positive blue.
3. Colour is never the only clue. A label, a legend or a number repeats it.
4. A chart with one series is drawn in `ink`. It needs no colour.
5. The main button is `ink` with `canvas` text. No coloured button.
6. No gradient, glow, coloured shadow, blur or glass.

### The highlighter

Use `<Highlight>` for exactly these things:

- the subject of an alert, and the number of alerts still to check;
- the searched word inside an extract;
- the strongest rising term, and the excess of the rising terms over their usual level;
- the five most answered authors of the reply network;
- the centre of the clover on the course page ("this app").

Nowhere else: not for the active menu line, a button, a title or a badge.

## Type

One family: **Schibsted Grotesk** (variable, drawn for a news publisher), stored in the
project so that it works offline. Author codes and commands use the system monospace.

| Tailwind name | Size / line | Weight | Use |
|---|---|---|---|
| `text-caption` | 14 / 20 | 400 | Dates, captions, axis labels. Nothing is smaller |
| `text-body` | 16 / 24 | 400 | Everything else |
| `text-lead` | 18 / 28 | 400 | The introduction of a page |
| `text-section` | 20 / 28 | 600 | Title of a section or of a chart |
| `text-title` | 32 / 40 (28 / 36 on a phone) | 600 | Title of the page |
| `text-figure` | 32 / 40 | 500 | A key figure |

- Two weights do the work: 400 and 600. 500 is for figures, the menu and buttons.
- Sentence case everywhere. No capitals with wide spacing, no italics.
- Every number that is compared uses `tabular-nums`.
- Text lines stay under 70 characters (`max-w-prose`).
- A link in a text is `PageLink` (this app) or `ExternalLink` (another site): in `ink`,
  weight 500, underlined.
- A number and its unit stay on one line: "6 148", "48,9 %", "18 h 19". `say` does it for
  our texts, `preventBadLineBreaks` for the texts of the API. The space inside a number is
  the ordinary non-breaking one: the font does not have the thin one.

## Space

A 4 px grid. Allowed steps: 4, 8, 12, 16, 20, 24, 32, 40, 48, 64.

- Inside a group 8 to 12, between groups 24 to 32, between sections 48 to 64.
- A section title is close to its own content (12 to 16), far from the one above.
- The page has 40 px of side padding, 24 on a tablet, 16 on a phone. The content is at
  most 1200 px wide and starts on the left, next to the menu.

## Surfaces

**A box must earn its place.** Sections are separated by space and, when needed, one
hairline. There are no cards around charts, figures or paragraphs.

A `surface` with a hairline is allowed for a real object: an input, a menu, the brief
(a sheet of paper), the alert under review.

- Radius: 6 for controls, 10 for a surface, 4 for a small tag. No pills, except the
  round switch.
- Shadow: only for something that floats (tooltip, list of choices, message, phone menu).
- Lists such as publications are rows with a hairline between them, not cards.

## Layout of the app

- Desktop (from 1024 px): a fixed side bar of 264 px and the page.
- Below: a top bar of 56 px with the name of the app and a menu button, which opens the
  same menu as a panel. Escape closes it, and the focus returns to the button.
- The side bar holds the name, the pages grouped by step of the course, and at the
  bottom the language and the theme.
- `PageHeader` holds the title, the introduction, and on the right the controls of
  *this* page: the period, the automatic refresh. A page that does not use the period
  does not show it. Each control has its label above it, the switch too.
- On a low screen (a projector of 1280 x 720), the `short:` classes tighten the side bar, so
  that the whole menu is visible without scrolling.
- On a phone, everything that a finger touches is at least 40 px high.
- A block that can stand in a narrow or a wide column looks at its own width
  (`@container`), not at the width of the screen.
- On paper only the content of the page is printed, always in the light colours. The brief is
  made for it.

## States

Every block that loads data has four states. `QueryBoundary` handles the first three.

| State | What the user sees |
|---|---|
| Loading | A `Skeleton` with the shape of the result. It appears after 150 ms, to avoid a flash |
| Error | What happened, how to fix it, and a button to try again |
| Empty | Why it is empty, and what to do. Never an example shown as if it were real |
| Refreshing | The old numbers stay in place. Only the time of the last update changes |

A failed refresh keeps the old numbers and says that they are old.

Buttons say what they do ("Confirmer l'alerte"), and say it is being done while they
wait. A saved decision is announced by a short message (`role="status"`). It covers the name
of the app for six seconds: the only place, always on screen, that holds no button.

An action that fails says first what did not happen ("La note n'est pas créée."), then why,
then what to do. The message stands beside the button: `ErrorMessage` with `failedAction`.

## Charts

- Every chart is inside `ChartFrame`: a title that says what is measured, one line of
  explanation, the drawing, and a button that shows the same numbers as a table.
- Horizontal bars are plain HTML. Only the timeline, the network and the clover are SVG.
- Bars start at zero, have square ends and carry their value. Grid lines are `line`. A very
  small value keeps one pixel, but zero has no bar.
- The parts of a tone bar are labelled when the label fits. The table has the others.
- A table wider than its column scrolls inside itself. A word is never cut in the middle.
- Details appear with the mouse **and** with the keyboard.
- Numbers and dates go through `useFormatting`: French and English differ.

## Motion

One curve, `cubic-bezier(0.22, 1, 0.36, 1)`. 150 ms for a hover, 200 ms for something
that opens. Only `color`, `background-color`, `border-color`, `opacity` and `transform`.
Nothing loops, nothing enters on load. Everything stops with `prefers-reduced-motion`.

## Icons

`lucide-react`, 18 px, stroke 1.5, in the colour of the text next to it. An icon is there
to find something faster (menu, search, external link), never to decorate. No emoji.

## Words

- Every text exists in both languages, side by side: `say('Alertes', 'Alerts')`.
- Plain words, sentence case, no exclamation mark, no full stop after a label.
- Course terms stay as the course writes them (*signaux faibles*, *part de voix*).
- Scores are called estimates, never facts.
- English is British, and written as an English speaker would say it, not word for word.

### English terms

| French | English |
|---|---|
| veille, processus de veille | monitoring, monitoring process |
| fiche de veille | monitoring plan |
| type de veille | monitoring type |
| tonalité | sentiment |
| à vérifier | to review |
| part de voix | share of voice |
| note (de 1 à 5), note (sur 100) | rating, score |
| actualité (d'une source) | timeliness |
| note de synthèse | summary brief |
| mémoire | archive |

A page has the same name in the menu and in its heading.
