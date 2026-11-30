"""The parts every page shares: the stylesheet, the top menu, the footer and the email box."""
from pathlib import Path

import streamlit as st

from dashboard import data
from dashboard.common import cached_health

SITE_NAME = "AI Regulation Tracker"
HEADLINE = "AI rules and deadlines, in plain English."
DESCRIPTION = ("We track new AI laws, rules and guidance from the EU and the US. Each one gets a short "
               "summary: who it affects, what to do, and by when.")
NOT_LEGAL_ADVICE = ("Not legal advice. The summaries are written by AI and can be wrong. "
                    "Always check the official source before you act.")
SOURCES_LINE = "Sources: EUR-Lex, EU AI Office, NIST, Federal Register and US state laws."
REPO_URL = "https://github.com/Omar-A-Abaza/regulation_tracker"
STYLESHEET = Path(__file__).resolve().parent / "static" / "site.css"
HERO_ART = Path(__file__).resolve().parent / "static" / "hero.svg"  # the drawing next to the headline

# The pages in the top menu, in order: (key in the pages dict, label).
MENU = [("home", "Home"), ("documents", "All documents")]


def load_css() -> None:
    st.html(STYLESHEET)


def hero_art() -> str:
    """The drawing next to the headline, on one line. (st.html removes SVG, so it goes through
    st.markdown, and one line means Markdown can't mistake any part of it for text formatting.)"""
    return " ".join(line.strip() for line in HERO_ART.read_text().splitlines() if line.strip())


def top_menu(pages: dict) -> None:
    with st.container(key="topbar", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        with st.container(key="wordmark", width="content"):
            st.page_link(pages["home"], label=SITE_NAME)
        with st.container(key="menu", horizontal=True, width="content", gap="small"):
            for key, label in MENU:
                st.page_link(pages[key], label=label)


def signup_form(where: str, *, note: str = "") -> None:
    """The weekly email box. Sign-up is not open yet (see docs/TODO.md, section 2), so nothing is
    saved: the box only checks the address and says so."""
    with st.form(f"signup-{where}", border=False, clear_on_submit=True):
        with st.container(horizontal=True, vertical_alignment="bottom", gap="small", key=f"signup-row-{where}"):
            email = st.text_input("Email address", placeholder="you@company.com", label_visibility="collapsed",
                                  key=f"email-{where}", autocomplete="email")
            sent = st.form_submit_button("Get the weekly email", type="primary")
    if sent:
        if data.looks_like_email(email):
            st.info("Thanks! Sign-up isn't open yet, so we did not save your address. Please check back soon.")
        else:
            st.warning("That doesn't look like an email address. Please check it and try again.")
    if note:
        st.caption(note)


def footer(pages: dict) -> None:
    health = cached_health()
    last = max((h.last_checked for h in health), default=None)
    checked = f"Last checked {data.nice_date(last.date())}." if last else "Not checked yet."
    with st.container(key="footer"):
        about, links, email = st.columns([5, 3, 5], gap="large")
        with about:
            st.markdown(f'<div class="foot-name">{SITE_NAME}</div>'
                        f'<p class="foot-text">{DESCRIPTION}</p>'
                        f'<p class="foot-note"><b>Not legal advice.</b> {NOT_LEGAL_ADVICE.removeprefix("Not legal advice. ")}</p>', unsafe_allow_html=True)
        with links:
            st.markdown('<div class="foot-head">Pages</div>', unsafe_allow_html=True)
            for key, label in MENU:
                st.page_link(pages[key], label=label)
            st.markdown(f'<a class="foot-link" href="{REPO_URL}" target="_blank" rel="noopener">'
                        "Source code on GitHub ↗</a>", unsafe_allow_html=True)
        with email:
            st.markdown('<div class="foot-head">Get the weekly email</div>'
                        '<p class="foot-text">One short email each Monday: what changed, and what is due.</p>',
                        unsafe_allow_html=True)
            signup_form("footer")
        st.markdown(f'<p class="foot-base">{SOURCES_LINE} {checked} Updated every Monday.</p>',
                    unsafe_allow_html=True)
