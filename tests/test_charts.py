"""The Home page charts: each one builds a valid chart from the right numbers."""
from datetime import date

from dashboard import charts


def layer_data(chart):
    spec = chart.to_dict()
    return spec, spec["datasets"][next(iter(spec["datasets"]))]


def test_per_month_line():
    spec, rows = layer_data(charts.per_month([(date(2026, 10, 1), 2), (date(2026, 11, 1), 0)]))
    assert [r["count"] for r in rows] == [2, 0]
    assert [layer["mark"]["type"] for layer in spec["layer"]] == ["line", "circle"]


def test_bars_keep_their_order_and_write_the_numbers():
    spec, rows = layer_data(charts.bars([("GPAI", 5), ("Other", 9)]))
    assert [r["label"] for r in rows] == ["GPAI", "Other"]
    assert spec["layer"][0]["encoding"]["y"]["sort"] == ["GPAI", "Other"]
    assert spec["layer"][1]["mark"]["type"] == "text"


def test_urgency_bars_use_the_urgency_colors():
    _, rows = layer_data(charts.urgency([("Action Required", 1), ("Watch", 2), ("Informational", 0), ("none", 3)]))
    colors = {r["label"]: r["color"] for r in rows}
    assert colors == {"Action required": "#c0392b", "Watch": "#c8650c", "Informational": "#2e7d4f",
                      "Not summarized yet": "#c3c9d3"}
    _, rows = layer_data(charts.urgency([("Action Required", 1), ("Watch", 2), ("Informational", 0), ("none", 0)]))
    assert [r["label"] for r in rows] == ["Action required", "Watch", "Informational"]
