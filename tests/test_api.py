import re

import pytest

from app import app


@pytest.fixture
def client():
    return app.test_client()


@pytest.mark.parametrize("query, expected, label", [
    ("start=2026-01-01&end=2026-03-31", "-44480.14", "Net loss"),
    ("start=2026-03-20&end=2026-03-20", "100.00", "Operating credits"),
    ("start=2026-05-01&end=2026-05-31", "0.00", "No posted revenue"),
    ("start=2026-03-02&end=2026-03-02", "8837.55", "Net profit"),
])
def test_page_matches_api(client, query, expected, label):
    data = client.get("/income-statement?" + query).get_json()
    assert data["net_income"] == expected
    page = client.get("/?" + query).get_data(as_text=True)
    assert label in page
    values = []
    for key, section in data["sections"].items():
        values.extend(row["amount"] for row in section["accounts"])
        values.append(section["subtotal"])
        if key != "revenue":
            values.append(data[{"cogs": "gross_profit", "operating_expenses": "operating_income",
                                "other_income": "net_income"}[key]])
    cells = re.findall(r"data-amount>([^<]+)<", page)
    assert [v.replace("$", "").replace(",", "").replace("(", "-").rstrip(")") for v in cells] == values
    assert all(re.fullmatch(r"-?\d+\.\d{2}", v) for v in values)


@pytest.mark.parametrize("query", ["start=2026-01-01", "start=2026-02-30&end=2026-03-01",
                                   "start=2026-04-01&end=2026-03-01", "start=20260101&end=2026-01-02"])
def test_bad_dates(client, query):
    response = client.get("/income-statement?" + query)
    assert response.status_code == 400 and response.json["error"]
    page = client.get("/?" + query)
    assert page.status_code == 400 and b'role="alert"' in page.data


def test_default_period_is_page_only(client):
    assert client.get("/income-statement").status_code == 400
    assert b"($44,480.14)" in client.get("/").data


def test_chart_scale_handles_zero_and_credit():
    from decimal import Decimal
    from app import chart

    zero = chart([("Software", Decimal("0.00"))])
    assert zero["origin"] == zero["bars"][0][3] == 0
    mixed = chart([("Credit", Decimal("-100.00")), ("Cost", Decimal("300.00"))])
    assert mixed["origin"] == 25
    assert mixed["bars"][0][2:] == (0, 25)
    assert mixed["bars"][1][2:] == (25, 75)


def test_drill_down_and_charts(client):
    page = client.get("/").get_data(as_text=True)
    assert page.count("<details ") == 9
    assert page.count("<figure ") == 2
    assert "JE-009" not in page and "JE-019" not in page
    software = page.split('id="account-6200"')[1].split("</details>")[0]
    assert "JE-018" in software and "JE-020" in software
    assert "$1,199.97" in software and "($100.00)" in software
    assert "$1,099.97" in software
    empty = client.get("/?start=2026-05-01&end=2026-05-02").get_data(as_text=True)
    assert "<figure " not in empty and empty.count("No posted entries") == 9


@pytest.mark.parametrize("start,end,month", [
    ("01-01", "01-31", "january"), ("02-01", "02-28", "february"),
    ("03-01", "03-31", "march"), ("01-01", "03-31", "march"),
])
def test_briefing_matches_reviewed_period(client, start, end, month):
    html = client.get(f"/?start=2026-{start}&end=2026-{end}").get_data(as_text=True)
    assert f"{month.title()} 2026 in review" in html
    assert "Read transcript" in html and "autoplay" not in html
    path = f"/static/briefings/{month}"
    for ext in (".vtt", ".jpg", ".mp4"):
        assert path + ext in html
        assert client.head(path + ext).status_code == 200
    assert client.get(path + ".mp4", headers={"Range": "bytes=0-99"}).status_code == 206


def test_custom_range_has_no_unrelated_recap(client):
    assert b"<video" not in client.get("/?start=2026-03-01&end=2026-03-20").data
