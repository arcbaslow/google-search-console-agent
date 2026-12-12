"""Offline contracts for opt-in Search Analytics reports."""

import json
import sys
from unittest.mock import MagicMock

import gsc_data
import gsc_mcp
import pytest

DATES = {"start_date": "2026-12-01", "end_date": "2026-12-02"}
SITE = "sc-domain:example.com"


@pytest.mark.parametrize("entry", ["cli", "mcp"])
@pytest.mark.parametrize("search_type", ["web", "webMultimodal", "discover"])
def test_scoped_request(entry, search_type, monkeypatch, capsys):
    service = MagicMock()
    api_query = service.searchanalytics.return_value.query
    ai = {"clicks": 4, "impressions": 140, "ctr": 4 / 140}
    overall = {"clicks": 22, "impressions": 860, "ctr": 22 / 860}
    if search_type != "discover":
        overall["position"] = 3
    api_query.return_value.execute.side_effect = [{"rows": [ai]}, {"rows": [overall]}]
    monkeypatch.setattr(gsc_data, "_get_service", lambda: service)
    for scope, row in [("generativeAi", ai), ("overall", overall), ("generativeAi", ai)]:
        if entry == "cli":
            argv = ["gsc_data", "--site", SITE, "--report", "--scope", scope,
                    "--start-date", DATES["start_date"], "--end-date", DATES["end_date"],
                    "--filter", "country = USA", "--search-type", search_type]
            monkeypatch.setattr(sys, "argv", argv)
            assert gsc_data.main() == 0
            result = json.loads(capsys.readouterr().out)
        else:
            dims = {} if scope == "generativeAi" else {"dimensions": []}
            result = gsc_mcp.search_analytics(SITE, scope=scope, search_type=search_type,
                                              filter_expr="country = USA", **dims, **DATES)
        assert result["scope"] == scope
        assert result["rows"] == [row]
    assert api_query.call_count == 2
    for call, scope in zip(api_query.call_args_list, ["generativeAi", "overall"]):
        assert call.kwargs == {"siteUrl": SITE, "body": {
            "scope": scope, "type": search_type, "startDate": DATES["start_date"],
            "endDate": DATES["end_date"], "dataState": "final", "dimensions": [],
            "startRow": 0, "rowLimit": 100, "dimensionFilterGroups": [{
                "groupType": "and", "filters": [{"dimension": "country",
                                                 "operator": "equals", "expression": "USA"}]}]}}


@pytest.mark.parametrize("args", [
    {"scope": "AI"}, {"search_type": "image"}, {"search_type": "googleNews"},
    {"dimensions": ["query"]}, {"dimensions": ["searchAppearance"]},
    {"dimensions": ["hour"], "data_state": "hourly_all"},
    {"filter_expr": "query = test"}, {"filter_expr": "date = 2026-12-01"},
    {"search_type": "discover", "dimensions": ["device"]},
    {"search_type": "discover", "filter_expr": "device = MOBILE"},
    {"compare_previous": True},
])
def test_invalid_scope_options_before_service(args, monkeypatch):
    service = MagicMock()
    monkeypatch.setattr(gsc_data, "_get_service", service)
    result = gsc_mcp.search_analytics(SITE, **({"scope": "generativeAi"} | args), **DATES)
    assert "error" in result
    service.assert_not_called()


def test_ai_empty_response(monkeypatch):
    service = MagicMock()
    service.searchanalytics.return_value.query.return_value.execute.return_value = {}
    monkeypatch.setattr(gsc_data, "_get_service", lambda: service)
    result = gsc_mcp.search_analytics(SITE, scope="generativeAi", **DATES)
    assert result["rows"] == [] and result["scope"] == "generativeAi"
    assert result["rows_returned"] == 0 and result["complete"]


def test_scope_help(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["gsc_data", "--help"])
    with pytest.raises(SystemExit) as exit_info:
        gsc_data.main()
    assert exit_info.value.code == 0
    help_text = capsys.readouterr().out
    assert "--scope {generativeAi,overall}" in help_text
    assert "omit --dimensions for totals" in help_text


def test_unscoped_request_and_result(monkeypatch):
    service = MagicMock()
    request = service.searchanalytics.return_value.query
    request.return_value.execute.return_value = {"rows": [{"keys": ["widget"]}]}
    monkeypatch.setattr(gsc_data, "_get_service", lambda: service)
    result = gsc_mcp.search_analytics(SITE, **DATES)
    request.assert_called_once_with(siteUrl=SITE, body={
        "type": "web", "startDate": DATES["start_date"], "endDate": DATES["end_date"],
        "dataState": "final", "dimensions": ["query"], "startRow": 0, "rowLimit": 100})
    assert "scope" not in result
    assert result["rows"][0] == {"query": "widget", "clicks": 0, "impressions": 0,
                                 "ctr": 0.0, "position": 0.0}


@pytest.mark.parametrize("search_type,current,previous", [
    ("discover", {}, {}), ("googleNews", {}, {}),
    ("web", {"position": 2}, {}), ("web", {}, {"position": 3}),
    ("web", {"position": 2}, {"position": 3}),
])
def test_overall_comparison_position(search_type, current, previous, monkeypatch):
    service = MagicMock()
    metrics = {"clicks": 5, "impressions": 100, "ctr": 0.05}
    service.searchanalytics.return_value.query.return_value.execute.side_effect = [
        {"rows": [metrics | current]}, {"rows": [metrics | previous]}]
    monkeypatch.setattr(gsc_data, "_get_service", lambda: service)
    result = gsc_mcp.search_analytics(SITE, scope="overall", search_type=search_type,
                                      compare_previous=True, **DATES)
    assert result["comparison_status"] == "provisional"
    assert result["current"]["rows"] == [metrics | current]
    assert result["previous"]["rows"] == [metrics | previous]
    expected = {"clicks_change_pct": 0, "impressions_change_pct": 0,
                "ctr_change_percentage_points": 0}
    if current and previous:
        expected["position_change"] = -1
    assert result["changes"] == expected
