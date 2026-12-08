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
    cells = re.findall(r"<td>(.*?)</td>", page)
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
