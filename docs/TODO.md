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

The site looks plain. Plan: collect ideas first, then change it.

- [ ] Look through the sites below and save 5 to 8 screenshots you like
- [ ] Write down what you like about each (colors, spacing, the font, how the numbers are shown)
- [ ] Pick one simple style: 1 main color, 1 font, lots of space
- [ ] Redo the home page first. It is the first thing people see.
- [ ] Check it on a phone
- [ ] Add a clear "not legal advice" line on the site itself

### Sites to get ideas from

**Data and tracker sites (closest to this project)**
- Our World in Data: https://ourworldindata.org (clear charts, calm design)
- EU AI Act Explorer: https://artificialintelligenceact.eu (a regulation site done well)
- IAPP US State Privacy Legislation Tracker: https://iapp.org (a tracker like ours)
- FiveThirtyEight and The Pudding: https://pudding.cool (data told as a story)

**Clean product sites (for layout, spacing, type)**
- Linear: https://linear.app
- Stripe: https://stripe.com
- Vercel: https://vercel.com
- Plausible Analytics: https://plausible.io (a simple, friendly dashboard)

**Galleries (search for "dashboard", "tracker", "timeline")**
- Mobbin: https://mobbin.com
- Land-book: https://land-book.com
- Dribbble: https://dribbble.com
- Awwwards: https://www.awwwards.com

Also check the Streamlit gallery: https://streamlit.io/gallery

## Later (only if you want)

- [ ] Hand-label about 30 documents and measure how often the AI summaries are right (cheap, and a strong point for the project)
- [ ] Run tests on every push (GitHub Actions)
- [ ] A short demo GIF in the README
- [ ] Remove the `mockups/` folder
- [ ] A custom domain name
