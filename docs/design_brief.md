# Design Brief: Website Redesign

The live site works but looks plain: https://gov-regulationtracker.streamlit.app/

**Goal:** a calm, clear look like Our World in Data, with Stripe-style polish in small places.

## Two tracks

- **Track 1 (now): redesign inside Streamlit.** Go as far as Streamlit allows, using custom HTML, SVG, CSS and JS (like `dashboard/static/fuse.html` already does).
- **Track 2 (later): rebuild in Next.js + TypeScript.** Only a plan for now. See `docs/TODO.md`.

Both tracks use the same design decisions below. The design is decided once.

---

## Shared design decisions

### Look

- Light only. White background, lots of white space.
- Serif font for headings. Sans-serif font for body text.
- One deep blue accent color.
- Red, orange and green are used **only** for urgency.
- Text-only wordmark. No logo.
- Fully designed for phones:
  - the big numbers stack
  - filters collapse
  - the timeline becomes a list

### Audience and tone

- **Who:** compliance and legal people at small companies.
- **Tone:** practical, precise, short.
- Says what to do and by when.

### Pages (4)

1. **Home**
   - Headline, plus 1 to 2 plain lines on what the site is
   - Email sign-up in the top section
   - 3 big numbers: **New this week**, **Action required**, **Next deadline**. Each one links to its list.
   - Then the fuse board
   - Then the charts
2. **Timeline / deadlines**
   - A horizontal time axis with bombs on it
   - Moved deadlines show the old and new dates
   - Becomes a list on phones
3. **All documents**
   - Search box
   - Filters: topic, source, urgency, date. Filters go in the link, so a filtered view can be shared.
   - Cards with an AI summary you can expand
   - A compact table view you can sort
4. **About / Method**
   - What is tracked, and which sources
   - How the AI summaries work, and their limits
   - Source health and when each source was last checked
   - A "facts that changed" list
   - A clear "not legal advice" note

### Fuse board

Keep the idea. Make it better.

- Detailed, illustrated bombs with a cartoon feel
- Animation:
  - a burning spark travels along each fuse
  - urgent bombs pulse or shake gently
  - fuses draw in when the page loads
- Respect `prefers-reduced-motion` (no movement for people who turn it off)
- Keep what already works (in `dashboard/fuse.py` and `dashboard/static/fuse.html`):
  - moved deadline = spliced fuse
  - passed deadline = exploded bomb

### Charts

Our World in Data style: clean lines and bars, plain headings.

- Documents per week (line)
- Documents by topic or source (bars)
- Urgency breakdown
- Deadlines over time (timeline)

### Images

- Charts and small flat category icons.
- **One drawing next to the headline** (changed Nov 29, 2026): a cartoon bomb whose fuse curls up to a spark, a law, and a calendar page with a deadline, over soft dots. It matches the fuse board. It's hidden on phones, so the headline and email box come first.
- A pale blue band behind the top section.
- No photos.

### Email sign-up

- In the top section of Home
- Plus a box in the footer of every page
- Backend rules are in `docs/TODO.md` section 2:
  - emails must **not** go in `data/tracker.db` (it is public)
  - double opt-in (a confirm link)
  - an unsubscribe link in every email

### Inspiration

- **Main:** https://ourworldindata.org
- **Polish:** https://stripe.com (top section, buttons, spacing)

---

## Track 1: Streamlit redesign (do now)

### Answers to the open questions (decided Nov 29, 2026)

| Question | Answer |
|---|---|
| Colors | Deep blue `#1b3a6b` for links, buttons and the wordmark. Text `#1c2230`, grey text `#5d6677`, lines `#e1e5eb`. For urgency only: red `#c0392b`, orange `#c8650c`, green `#2e7d4f`. |
| Fonts | **Source Serif** for headings, **Source Sans** for body text. Streamlit ships both, so nothing loads from Google. That's also better for visitors' privacy. The fuse board's frame loads the same font files. |
| Where the look lives | The theme is in `.streamlit/config.toml` (light only). Extra styling is in `dashboard/static/site.css`. |
| Top menu | Streamlit's own menu is hidden. Ours is a text wordmark plus page links, in `dashboard/site.py`. |
| Footer on every page | `app.py` draws it after each page. |
| Streamlit's own parts | The "⋮" menu and the status widget are hidden. The header bar stays, because on phones it holds the button that opens the filters. |
| Charts | Altair (it comes with Streamlit), styled like Our World in Data. Hand-made SVG is only for the fuse board. |
| "Documents per week" chart | Shown per **month** instead. Most weeks have 0 or 1 documents, so a weekly line was almost flat. |
| Bomb art | Inline SVG. All bombs share one set of shading, so 20+ bombs stay light. On phones, each fuse sits under its title. |
| Fuse details | A panel beside the board shows the fuse you point at, so nothing on the page moves. On phones, tapping a fuse opens its details under it. (A pop-up card was tried first: it made the frame grow and pushed the page down.) |
| Smooth motion | Animate only `transform` and `opacity`, never `left` or `width`. Moving the glow with `left` cost about 310 layout passes a second; now it's 0. Animations pause when the board is off screen. |
| "Next deadline" link | Goes to the fuse board lower on Home for now. Point it at the Timeline page once that page exists. |
| Sign-up form | Looks only, for now. It checks the address, says sign-up isn't open yet, and saves nothing. |
| Site name | **AI Regulation Tracker** (unchanged). |
| Headline | "AI rules and deadlines, in plain English." |
| Description | "We track new AI laws, rules and guidance from the EU and the US. Each one gets a short summary: who it affects, what to do, and by when." |
| Tests | 154 pass (there were 130). The new ones cover Home, the menu and footer, the email box, the chart numbers, and the new link options. |

### Files changed so far (Home)

- `.streamlit/config.toml`: the theme
- `dashboard/app.py`: top menu, the page, then the footer
- `dashboard/site.py` and `dashboard/static/site.css`: the shared menu, footer, email box and styling (new)
- `dashboard/home.py`: the Home page (new; it replaced `fuse_board.py`)
- `dashboard/charts.py`: the charts (new)
- `dashboard/fuse.py` and `dashboard/static/fuse.html`: the new bombs, animation and fonts
- `dashboard/data.py`: numbers for the charts, and the email check
- `dashboard/common.py`: finds the font files for the fuse board
- `dashboard/documents.py`: two new link options (`?new=week`, `?sort=`)
- `tests/`, `README.md`, `docs/images/home.png`

Still to come: new `timeline.py` and `about.py` pages, and a redo of `documents.py`.

### How to check the look

Run the app and look at it in a browser after each change, on a wide screen and a phone-sized one.
The visual work (bombs, animation, layout) needs many look-and-fix rounds.

---

## Track 2: TypeScript rebuild (later)

The plan is in `docs/TODO.md`, under "Track 2". It reuses the same pages, words, colors, bomb art and animation from Track 1.
