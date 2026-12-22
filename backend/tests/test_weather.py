"""Open-Meteo rejects past_days together with start_date/end_date
(weather-recent-dates-conflicting-params). No network: requests.get is faked."""
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import weather  # noqa: E402


@pytest.mark.parametrize("offset", [-30, -5, -1, 0, 3])
def test_only_one_way_of_naming_the_day_is_sent(monkeypatch, offset):
    sent = {}

    class _Resp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"daily": {"time": ["x"], "weathercode": [0]}}

    def fake_get(url, params, timeout):
        sent.update(params)
        return _Resp()

    monkeypatch.setattr(weather.requests, "get", fake_get)
    day = (date.today() + timedelta(days=offset)).isoformat()
    assert weather.get_weather(0.0, 0.0, day)["ok"]
    assert sent["start_date"] == sent["end_date"] == day
    assert "past_days" not in sent and "forecast_days" not in sent
