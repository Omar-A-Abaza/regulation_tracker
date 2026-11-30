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

- Charts and small flat category icons only
- No photos
- No big hero picture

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

### Open questions to answer first

- **Colors and fonts.** Pick the palette and the font pair. Decide how to load fonts: custom CSS through `st.markdown`, or inside the HTML component.
- **What Streamlit allows.** Check: a custom top menu, a footer on every page, hiding Streamlit's default parts, and charts as hand-made SVG vs. Altair or Plotly.
- **Bomb art.** Make it as reusable inline SVG. It must stay readable with 20+ bombs, and on phones.
- **Sign-up form.** A form that only shows the UI is fine for now. Real sending is the TODO item, because it needs a private place to store emails.
- **Site name and description.** The name and the 1 to 2 line description are not chosen yet.
- **Tests.** Keep the 130 tests passing. Add tests for the new pages.

### Note on light mode

`.streamlit/config.toml` has no `[theme]` section on purpose, so the site follows the computer's light or dark setting. The new look is light only. So it is now fine to add a `[theme]` section. Update the comment in that file when you do.

### Files likely touched (confirm before starting)

- `dashboard/app.py`
- `dashboard/common.py`
- `dashboard/fuse.py`
- `dashboard/fuse_board.py`
- `dashboard/static/fuse.html`
- `dashboard/documents.py`
- `dashboard/data.py`
- `.streamlit/config.toml`
- New pages: home, timeline, about
- A new shared stylesheet
- `docs/images/` (new screenshots)
- `README.md`

### How to build it

- **Model:** Claude Fable 5.2 (the most capable). Claude Opus 5.5 is a good second choice.
- **Effort:** high for the plan. xhigh for the visual work (bombs, animation, layout), because it needs many look-and-fix rounds.
- Use one agent that can run the app and look at screenshots, so it can check what it draws.

---

## Track 2: TypeScript rebuild (later)

The plan is in `docs/TODO.md`, under "Track 2". It reuses the same pages, words, colors, bomb art and animation from Track 1.
