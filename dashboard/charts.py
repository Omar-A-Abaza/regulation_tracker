"""Charts for the Home page, in a calm "Our World in Data" style: plain lines and bars,
light grid lines, numbers written on the bars instead of a legend.

No Streamlit in this file: each function returns an Altair chart, so it's easy to test.
"""
from datetime import date

import altair as alt
import pandas as pd

from dashboard import data

BLUE = "#1b3a6b"
TEXT = "#1c2230"
MUTED = "#5d6677"
GRID = "#e8ebf0"
URGENCY_COLORS = {"Action Required": "#c0392b", "Watch": "#c8650c", "Informational": "#2e7d4f",
                  "none": "#c3c9d3"}
URGENCY_LABELS = {"Action Required": "Action required", "Watch": "Watch", "Informational": "Informational",
                  "none": "Not summarized yet"}
BAR_PX = 30  # height of one bar row


def _style(chart: alt.Chart) -> alt.Chart:
    return (chart
            .configure_view(stroke=None)
            .configure_axis(labelColor=MUTED, labelFontSize=13, titleColor=MUTED, titleFontWeight="normal",
                            domain=False, ticks=False, gridColor=GRID, labelPadding=6)
            .configure_text(color=TEXT, fontSize=13))


def per_month(rows: list[tuple[date, int]]) -> alt.Chart:
    """A line: documents published each month."""
    df = pd.DataFrame({"month": [pd.Timestamp(m) for m, _ in rows], "count": [n for _, n in rows]})
    base = alt.Chart(df).encode(
        x=alt.X("month:T", title=None, axis=alt.Axis(format="%b %Y", labelAngle=0, grid=False, tickCount="month",
                                                     labelOverlap=True)),
        y=alt.Y("count:Q", title=None, axis=alt.Axis(tickMinStep=1, format="d", tickCount=4)),
        tooltip=[alt.Tooltip("month:T", title="Month", format="%B %Y"), alt.Tooltip("count:Q", title="Documents")],
    )
    line = base.mark_line(color=BLUE, strokeWidth=2.5)
    dots = base.mark_circle(color=BLUE, size=36, opacity=1)
    return _style((line + dots).properties(height=230))


def bars(rows: list[tuple[str, int]], *, colors: dict[str, str] | None = None) -> alt.Chart:
    """Horizontal bars, biggest first, with the number at the end of each bar."""
    df = pd.DataFrame({"label": [k for k, _ in rows], "count": [n for _, n in rows]})
    df["color"] = [(colors or {}).get(k, BLUE) for k in df["label"]]
    order = list(df["label"])
    base = alt.Chart(df).encode(
        y=alt.Y("label:N", sort=order, title=None, axis=alt.Axis(labelLimit=180, labelColor=TEXT)),
        x=alt.X("count:Q", title=None, axis=None, scale=alt.Scale(domainMin=0, nice=False,
                                                                 domainMax=max([1, *df["count"]]) * 1.15)),
        tooltip=[alt.Tooltip("label:N", title=" "), alt.Tooltip("count:Q", title="Documents")],
    )
    bar = base.mark_bar(cornerRadiusEnd=2, height=BAR_PX - 10).encode(color=alt.Color("color:N", scale=None))
    text = base.mark_text(align="left", dx=6, fontWeight=600).encode(text="count:Q")
    return _style((bar + text).properties(height=BAR_PX * max(1, len(df))))


def urgency(rows: list[tuple[str, int]]) -> alt.Chart:
    """Documents per AI urgency level, in red, orange, green and gray. "Not summarized yet" is
    left out when there are none."""
    labelled = [(URGENCY_LABELS[k], n) for k, n in rows if n or k != "none"]
    colors = {URGENCY_LABELS[k]: c for k, c in URGENCY_COLORS.items()}
    return bars(labelled, colors=colors)


def topics(docs: list[data.DocRow]) -> alt.Chart:
    return bars(data.count_by_topic(docs))


def sources(docs: list[data.DocRow]) -> alt.Chart:
    return bars(data.count_by_source(docs))
