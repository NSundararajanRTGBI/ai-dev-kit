"""Unit tests for DATABRICKS_MCP_TOOLS group selection.

Pure tests over ``tool_selection.resolve_tool_modules`` — no Databricks credentials
or server import side effects required.
"""

import pytest

from databricks_mcp_server.tool_selection import TOOL_GROUPS, resolve_tool_modules

# Small fixed map so assertions don't churn when real groups are added/renamed.
# "dashboards" -> "aibi_dashboards" exercises the token != module-name case.
SAMPLE = {"sql": "sql", "user": "user", "apps": "apps", "dashboards": "aibi_dashboards"}


def test_none_loads_all():
    assert resolve_tool_modules(None, SAMPLE) == (list(SAMPLE.values()), [])


def test_empty_string_loads_all():
    assert resolve_tool_modules("", SAMPLE) == (list(SAMPLE.values()), [])


def test_whitespace_only_loads_all():
    assert resolve_tool_modules("   ", SAMPLE) == (list(SAMPLE.values()), [])


def test_single_valid_token():
    assert resolve_tool_modules("sql", SAMPLE) == (["sql"], [])


def test_valid_subset_preserves_request_order():
    assert resolve_tool_modules("user,sql", SAMPLE) == (["user", "sql"], [])


def test_token_maps_to_renamed_module():
    assert resolve_tool_modules("dashboards", SAMPLE) == (["aibi_dashboards"], [])


def test_mixed_valid_and_unknown_keeps_valid_reports_unknown():
    assert resolve_tool_modules("sql,bogus,user", SAMPLE) == (["sql", "user"], ["bogus"])


def test_empty_after_strip_tokens_are_skipped():
    # "sql, ,user," — blank/whitespace tokens and trailing commas must not count.
    assert resolve_tool_modules("sql, ,user,", SAMPLE) == (["sql", "user"], [])


def test_duplicate_tokens_deduped_order_preserved():
    assert resolve_tool_modules("sql,user,sql", SAMPLE) == (["sql", "user"], [])


def test_all_unknown_fails_closed():
    # Security-critical: restriction intent + all typos must NOT silently load all.
    with pytest.raises(ValueError, match="no known tool groups"):
        resolve_tool_modules("vectr_search,nope", SAMPLE)


def test_real_groups_default_loads_everything():
    modules, unknown = resolve_tool_modules(None, TOOL_GROUPS)
    assert unknown == []
    assert modules == list(TOOL_GROUPS.values())
    assert len(modules) == len(TOOL_GROUPS)


def test_real_groups_six_group_set():
    requested = "sql,apps,vector_search,user,unity_catalog,serving"
    modules, unknown = resolve_tool_modules(requested, TOOL_GROUPS)
    assert unknown == []
    # Order must match the requested token order (not just set membership).
    assert modules == [
        "sql",
        "apps",
        "vector_search",
        "user",
        "unity_catalog",
        "serving",
    ]
