# TODO

Things left to do. Not started yet. The live site is at https://gov-regulationtracker.streamlit.app/

## 1. Add the secrets (about 10 minutes)

The weekly job needs 4 keys. Without them it can't summarize or send email.

- [ ] In GitHub: repo **Settings → Secrets and variables → Actions → New repository secret**
- [ ] Add `ANTHROPIC_API_KEY`
- [ ] Add `SMTP_USER` (the Gmail address that sends)
- [ ] Add `SMTP_PASSWORD` (a Gmail app password, not the normal one)
- [ ] Add `ALERT_TO` (who gets the email)
- [ ] Copy the values from the local `.env`. Never paste them in chat or commit them.
- [ ] Test: **Actions** tab, pick the weekly workflow, click **Run workflow**
- [ ] Set a monthly spending limit in the Anthropic console

## 2. Let visitors sign up for the weekly email

Goal: a visitor types their email on the website, and gets the weekly update.

**Important:** do NOT save emails in `data/tracker.db`. That file is in a public repo, so anyone could read the emails. Keep emails somewhere private.

- [ ] Pick a private place for emails. Easiest options: Supabase or Neon (free database), or Resend "Audiences".
- [ ] Add a "Subscribe" page to the dashboard (one email box and a button)
- [ ] Check the email looks real. Block duplicates.
- [ ] Send a confirmation email with a link. Only confirmed people get the weekly email ("double opt-in").
- [ ] Put an unsubscribe link in every email (one click, no login)
- [ ] Add a contact or address line in the footer (needed for CAN-SPAM)
- [ ] Switch from Gmail to an email service (Resend or Postmark, both have free tiers). Gmail is fine for you alone, not for strangers.
- [ ] Change the weekly job so it sends to every confirmed subscriber
- [ ] Add a short privacy note: what we store (email and dates) and why
- [ ] Limit sign-ups per visitor so bots can't spam it
- [ ] Write tests for sign-up, confirm and unsubscribe

## 3. Make the website look better

The site looks plain. The design is now decided. All the details are in [design_brief.md](design_brief.md).

**Chosen style:** Our World in Data (main look) and Stripe (polish: top section, buttons, spacing).

- [x] Collect ideas from other sites
- [x] Pick one style: white, lots of space, serif headings, sans-serif body, 1 deep blue accent

### Track 1: Streamlit redesign (do now)

Follow [design_brief.md](design_brief.md).

- [x] Answer the open questions in the brief (colors, fonts, site name, what Streamlit allows)
- [x] Redo the home page first. It is the first thing people see.
- [x] Make the fuse board better (illustrated bombs, animation)
- [x] Add the charts
- [x] Add the top menu, and the footer with the email box on every page (the box is looks only, until section 2 is done)
- [ ] Build the timeline page. Then point Home's "Next deadline" link at it.
- [ ] Redo the All documents page (search, filters, cards, table)
- [ ] Build the About / Method page, with a clear "not legal advice" note
- [ ] Check every page on a phone (Home is done)
- [ ] Keep the tests passing (154 now). Add tests for each new page.
- [ ] Take new screenshots for `docs/images/` and the README (Home is done)

### Sites to get ideas from

**Data and tracker sites (closest to this project)**
- Our World in Data: https://ourworldindata.org (clear charts, calm design) **← chosen: main look**
- EU AI Act Explorer: https://artificialintelligenceact.eu (a regulation site done well)
- IAPP US State Privacy Legislation Tracker: https://iapp.org (a tracker like ours)
- FiveThirtyEight and The Pudding: https://pudding.cool (data told as a story)

**Clean product sites (for layout, spacing, type)**
- Linear: https://linear.app
- Stripe: https://stripe.com **← chosen: polish**
- Vercel: https://vercel.com
- Plausible Analytics: https://plausible.io (a simple, friendly dashboard)

**Galleries (search for "dashboard", "tracker", "timeline")**
- Mobbin: https://mobbin.com
- Land-book: https://land-book.com
- Dribbble: https://dribbble.com
- Awwwards: https://www.awwwards.com

Also check the Streamlit gallery: https://streamlit.io/gallery

## 4. Track 2: TypeScript rebuild plan (later)

Only a plan. Not built now. Start only after Track 1 is done.

- **What:** rebuild the site in Next.js with strict TypeScript. Based on Option B in `regulation_tracker_launch_plan.md`.
- **Parts:**
  - Front end: Next.js on Vercel
  - API: FastAPI, read-only
  - Database: Postgres (Neon or Supabase)
  - Email: Resend or Postmark
- **Reuse from Track 1:** the same pages, words, colors, bomb art and animation. See [design_brief.md](design_brief.md).
- **Why:** full control of the design, a real sign-up flow, and a stronger portfolio piece.
- **Keep the Streamlit site live** as the fallback until the new site is done.
- **Time:** about 5 to 8 days.

Steps:
- [ ] Write the full build plan
- [ ] Move the data from SQLite to Postgres
- [ ] Build the read-only API
- [ ] Build the 4 pages in Next.js
- [ ] Add the real sign-up flow (rules in section 2)
- [ ] Go live, then switch off the Streamlit site

## Later (only if you want)

- [ ] Hand-label about 30 documents and measure how often the AI summaries are right (cheap, and a strong point for the project)
- [ ] Run tests on every push (GitHub Actions)
- [ ] A short demo GIF in the README
- [ ] Remove the `mockups/` folder
- [ ] A custom domain name
