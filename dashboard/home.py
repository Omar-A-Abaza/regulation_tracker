"""Home: what the site is, the email sign-up, three big numbers, the fuse board, then charts."""
from datetime import date
from html import escape

import streamlit as st

from dashboard import charts, data, fuse, site
from dashboard.common import cached_documents, cached_health, cached_milestones, font_urls, show_html
from database.models import utcnow

docs = cached_documents()
health = cached_health()
now, today = utcnow(), date.today()
items = fuse.build_items(cached_milestones(), docs, today)
head = fuse.header(docs, health, now, today)
upcoming = [i for i in items if i["urgency"] != "blown"]
summarized = sum(1 for d in docs if d.summary)


def stat(label: str, value: str, note: str, *, tone: str = "") -> None:
    """One big number: a label, the number, and a short line under it."""
    st.markdown(f'<div class="stat-label">{escape(label)}</div>'
                f'<div class="stat-value {tone}">{escape(value)}</div>'
                f'<div class="stat-note">{escape(note)}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- top section

with st.container(key="hero"):
    words, art = st.columns([1.25, 1], gap="large", vertical_alignment="center")
    with words:
        st.markdown('<p class="eyebrow">EU and US · AI laws, rules and guidance</p>', unsafe_allow_html=True)
        st.title(site.HEADLINE, anchor=False)
        st.markdown(f'<p class="lede">{site.DESCRIPTION}</p>', unsafe_allow_html=True)
        site.signup_form("home", note="One short email each Monday. Sign-up opens soon.")
    with art, st.container(key="hero-art"):
        st.markdown(site.hero_art(), unsafe_allow_html=True)

if not health:
    st.warning("The scrapers haven't run yet, so this page only shows the timeline and the starting data. "
               "Run `python main.py scrape` to check the websites.")

# ---------------------------------------------------------------- three big numbers

new_col, action_col, next_col = st.columns(3, gap="medium")
with new_col, st.container(border=True, key="stat-new"):
    new = head["new_this_week"]
    stat("New this week", str(new),
         f"document{'s' if new != 1 else ''} found in the last 7 days" if new
         else "No new documents in the last 7 days.")
    if head["new_this_week"]:
        st.page_link("documents.py", label="See them →", query_params={"new": "week"})
    else:
        st.page_link("documents.py", label="See the latest →", query_params={"sort": "Newest found"})
with action_col, st.container(border=True, key="stat-action"):
    stat("Action required", str(head["needs_action"]),
         "documents from the last 90 days, rated by AI" if summarized
         else "No AI summaries yet. They come with the weekly update.",
         tone="red" if head["needs_action"] else "")
    st.page_link("documents.py", label="See the list →",
                 query_params={"urgency": "Action Required", "range": "Last 90 days"})
with next_col, st.container(border=True, key="stat-next"):
    if upcoming:
        nxt = upcoming[0]
        days = nxt["days"]
        stat("Next deadline", "Today" if days == 0 else f"{days} day{'s' if days != 1 else ''}",
             f"{nxt['title']} · {nxt['date_label']}", tone=nxt["urgency"])
    else:
        stat("Next deadline", "None", "No upcoming deadlines are tracked.")
    st.markdown('<a class="stat-link" href="#deadlines" target="_self">See all deadlines ↓</a>',
                unsafe_allow_html=True)

failing = head["failing"]
last_checked = max((h.last_checked for h in health), default=None)
late = last_checked is not None and data.check_is_late(last_checked, now)
if not head["sources"]:
    status = '<span class="dot bad"></span>Sources not checked yet'
elif failing:
    status = f'<span class="dot bad"></span>Not working: <b>{escape(", ".join(failing))}</b>'
else:
    status = f'<span class="dot {"late" if late else "ok"}"></span>All {head["sources"]} sources working'
if head["updated"]:
    status += f' · Last checked <b>{head["updated"]}</b> ({head["updated_ago"]})'
status += " · The weekly check is late" if late else " · Checked every Monday"
st.markdown(f'<p class="status-line">{status}</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------- the fuse board

st.header("Deadlines", anchor="deadlines")
st.markdown('<p class="section-lede">Every deadline is a bomb, and its fuse is the time left. '
            "Red: within 30 days. Orange: within 90 days. Hover, tap or tab to a fuse for what it means "
            "and what to do.</p>", unsafe_allow_html=True)
show_html(fuse.render(items, fonts=font_urls()), fallback_height=fuse.frame_height(items))

# ---------------------------------------------------------------- charts

st.header("What's being published", anchor="charts")
st.markdown(f'<p class="section-lede">All {len(docs)} documents we track, by month, topic, source and '
            "urgency.</p>", unsafe_allow_html=True)


def chart_box(key: str, title: str, subtitle: str, chart, *, note: str = "") -> None:
    with st.container(key=f"chart-{key}"):
        st.subheader(title, anchor=False)
        st.caption(subtitle)
        if chart is None:
            st.info(note)
        else:
            st.altair_chart(chart, width="stretch")
            if note:
                st.caption(note)


left, right = st.columns(2, gap="large")
with left:
    chart_box("month", "New documents each month", "By date published, over the last 12 months.",
              charts.per_month(data.docs_per_month(docs, today)))
with right:
    chart_box("topic", "Documents by topic", "A document can cover more than one topic.", charts.topics(docs))
left, right = st.columns(2, gap="large")
with left:
    chart_box("source", "Documents by source", "Where each document was found.", charts.sources(docs))
with right:
    if summarized:
        chart_box("urgency", "How urgent are they?", "The AI's rating of each document.",
                  charts.urgency(data.count_by_urgency(docs)),
                  note="AI ratings can be wrong. Check the source before you act.")
    else:
        chart_box("urgency", "How urgent are they?", "The AI's rating of each document.", None,
                  note="No documents have an AI summary yet, so there are no ratings to show. "
                       "Summaries are added by the weekly update.")
