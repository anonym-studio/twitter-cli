"""Tests for the trends command: parser, client fetch/resolve, and CLI."""

from __future__ import annotations

import json

import pytest
from click.testing import CliRunner

from twitter_cli.cli import cli
from twitter_cli.client import DEFAULT_TREND_WOEID, TwitterClient
from twitter_cli.exceptions import InvalidInputError
from twitter_cli.models import Trend
from twitter_cli.parser import parse_trends_response
from twitter_cli.serialization import trends_to_data


class TestParseTrendsResponse:
    def test_parses_fixture_with_mixed_volumes(self, fixture_loader) -> None:
        trends = parse_trends_response(fixture_loader("trends_place_japan.json"))

        # The empty-name entry in the fixture is skipped.
        assert len(trends) == 3

        first = trends[0]
        assert first.name == "死刑求刑"
        assert first.tweet_volume == 10833
        assert first.rank == 1
        assert first.is_promoted is False
        assert first.url.startswith("https://x.com/search?q=")
        assert first.query

        second = trends[1]
        assert second.name == "#フライングクリスマス"
        assert second.tweet_volume is None
        assert second.rank == 2

        third = trends[2]
        assert third.name == "#アプリストアもauPAY"
        assert third.tweet_volume == 10411
        assert third.is_promoted is True
        assert third.rank == 3

    def test_empty_and_malformed_payloads(self) -> None:
        assert parse_trends_response([]) == []
        assert parse_trends_response({}) == []
        assert parse_trends_response(None) == []
        assert parse_trends_response([{"trends": "not-a-list"}]) == []
        assert parse_trends_response([{"trends": [{"url": "https://x.com"}]}]) == []

    def test_serialization_shape(self, fixture_loader) -> None:
        data = trends_to_data(parse_trends_response(fixture_loader("trends_place_japan.json")))
        assert data[0] == {
            "rank": 1,
            "name": "死刑求刑",
            "url": data[0]["url"],
            "query": data[0]["query"],
            "tweetVolume": 10833,
            "isPromoted": False,
        }
        assert data[1]["tweetVolume"] is None
        assert data[2]["isPromoted"] is True


def _bare_client() -> TwitterClient:
    client = TwitterClient.__new__(TwitterClient)
    client._max_count = 200
    return client


class TestFetchTrends:
    def test_fetch_trends_requests_place_endpoint_and_truncates(self, fixture_loader) -> None:
        client = _bare_client()
        calls = []

        def mock_api_get(url):
            calls.append(url)
            return fixture_loader("trends_place_japan.json")

        client._api_get = mock_api_get
        trends = client.fetch_trends(woeid=23424856, count=2)

        assert calls == ["https://x.com/i/api/1.1/trends/place.json?id=23424856"]
        assert [t.name for t in trends] == ["死刑求刑", "#フライングクリスマス"]

    def test_fetch_trends_default_woeid_is_japan(self, fixture_loader) -> None:
        client = _bare_client()
        calls = []
        client._api_get = lambda url: (calls.append(url), fixture_loader("trends_place_japan.json"))[1]

        client.fetch_trends()

        expected = "https://x.com/i/api/1.1/trends/place.json?id=" + str(DEFAULT_TREND_WOEID)
        assert calls == [expected]

    def test_fetch_trends_nonpositive_count_short_circuits(self) -> None:
        client = _bare_client()
        client._api_get = lambda url: pytest.fail("should not be called")
        assert client.fetch_trends(count=0) == []


_PLACES = [
    {"name": "Worldwide", "woeid": 1, "country": "", "country_code": "", "place_type": "Supername"},
    {"name": "Japan", "woeid": 23424856, "country": "Japan", "country_code": "JP", "place_type": "Country"},
    {"name": "Tokyo", "woeid": 1118370, "country": "Japan", "country_code": "JP", "place_type": "Town"},
    {"name": "Osaka", "woeid": 15015370, "country": "Japan", "country_code": "JP", "place_type": "Town"},
]


class TestResolveTrendWoeid:
    def _client(self) -> TwitterClient:
        client = _bare_client()
        client.fetch_trend_places = lambda use_cache=True: list(_PLACES)
        return client

    def test_english_names_case_insensitive(self) -> None:
        client = self._client()
        assert client.resolve_trend_woeid("Japan") == 23424856
        assert client.resolve_trend_woeid("tokyo") == 1118370
        assert client.resolve_trend_woeid(" TOKYO ") == 1118370

    def test_japanese_aliases(self) -> None:
        client = self._client()
        assert client.resolve_trend_woeid("日本") == 23424856
        assert client.resolve_trend_woeid("東京") == 1118370
        assert client.resolve_trend_woeid("大阪") == 15015370
        assert client.resolve_trend_woeid("全世界") == 1

    def test_unknown_location_raises(self) -> None:
        client = self._client()
        with pytest.raises(InvalidInputError):
            client.resolve_trend_woeid("Atlantis")

    def test_empty_location_raises(self) -> None:
        client = self._client()
        with pytest.raises(InvalidInputError):
            client.resolve_trend_woeid("  ")


class TestTrendsCli:
    def test_trends_json_envelope(self, monkeypatch) -> None:
        class FakeClient:
            def fetch_trends(self, woeid=DEFAULT_TREND_WOEID, count=20):
                assert woeid == DEFAULT_TREND_WOEID
                return [
                    Trend(name="死刑求刑", tweet_volume=10833, rank=1),
                    Trend(name="#フライングクリスマス", tweet_volume=None, rank=2),
                ]

        monkeypatch.setattr(
            "twitter_cli.cli._get_client", lambda config=None, quiet=False: FakeClient()
        )
        runner = CliRunner()
        result = runner.invoke(cli, ["trends", "--json"])
        assert result.exit_code == 0
        payload = json.loads(result.output)
        assert payload["ok"] is True
        assert payload["schema_version"] == "1"
        assert [t["name"] for t in payload["data"]] == ["死刑求刑", "#フライングクリスマス"]
        assert payload["data"][1]["tweetVolume"] is None

    def test_trends_location_takes_precedence(self, monkeypatch) -> None:
        seen = {}

        class FakeClient:
            def resolve_trend_woeid(self, location):
                seen["location"] = location
                return 1118370

            def fetch_trends(self, woeid=DEFAULT_TREND_WOEID, count=20):
                seen["woeid"] = woeid
                seen["count"] = count
                return [Trend(name="完全比例代表制", rank=1)]

        monkeypatch.setattr(
            "twitter_cli.cli._get_client", lambda config=None, quiet=False: FakeClient()
        )
        runner = CliRunner()
        result = runner.invoke(cli, ["trends", "--location", "Tokyo", "--max", "5", "--json"])
        assert result.exit_code == 0
        assert seen == {"location": "Tokyo", "woeid": 1118370, "count": 5}
