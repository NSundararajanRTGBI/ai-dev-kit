"""DATABRICKS_MCP_TOOLS group selection — pure helpers, importable without side effects.

Kept separate from ``server.py`` so the parsing/validation logic can be unit-tested
without triggering the server's tool-registration import side effects.
"""

from __future__ import annotations

# Maps the public group token (what an operator sets in DATABRICKS_MCP_TOOLS) to the
# tool module name under ``databricks_mcp_server.tools``. Token == module name except
# where the module file is named differently (e.g. ``dashboards`` -> ``aibi_dashboards``).
TOOL_GROUPS: dict[str, str] = {
    "sql": "sql",
    "compute": "compute",
    "file": "file",
    "pipelines": "pipelines",
    "jobs": "jobs",
    "agent_bricks": "agent_bricks",
    "dashboards": "aibi_dashboards",
    "serving": "serving",
    "unity_catalog": "unity_catalog",
    "volume_files": "volume_files",
    "genie": "genie",
    "manifest": "manifest",
    "vector_search": "vector_search",
    "lakebase": "lakebase",
    "user": "user",
    "apps": "apps",
    "workspace": "workspace",
    "pdf": "pdf",
}


def resolve_tool_modules(
    requested: str | None,
    group_map: dict[str, str] | None = None,
) -> tuple[list[str], list[str]]:
    """Resolve a ``DATABRICKS_MCP_TOOLS`` value into the tool modules to import.

    Args:
        requested: Raw env-var value. ``None``/empty/whitespace selects ALL groups
            (backward-compatible default — existing setups are unaffected).
        group_map: token -> module-name mapping. Defaults to ``TOOL_GROUPS``.

    Returns:
        ``(modules, unknown_tokens)`` — ``modules`` is the de-duplicated,
        order-preserving list of module names to import; ``unknown_tokens`` lists
        any tokens that matched no known group (so the caller can warn).

    Raises:
        ValueError: if ``requested`` is non-empty but matches ZERO known groups.
            This fails CLOSED: an operator who sets the var to restrict the tool
            surface and mistypes every token must never silently receive the full,
            unrestricted tool set.
    """
    group_map = TOOL_GROUPS if group_map is None else group_map

    if requested is None or not requested.strip():
        # dict.fromkeys de-dupes while preserving order, matching the restricted
        # path below so both branches behave identically if aliases are ever added.
        return list(dict.fromkeys(group_map.values())), []

    tokens = [t.strip() for t in requested.split(",") if t.strip()]
    unknown = [t for t in tokens if t not in group_map]

    modules: list[str] = []
    seen: set[str] = set()
    for token in tokens:
        if token in group_map:
            module = group_map[token]
            if module not in seen:
                seen.add(module)
                modules.append(module)

    if not modules:
        raise ValueError(
            f"DATABRICKS_MCP_TOOLS={requested!r} matched no known tool groups "
            f"(unknown tokens: {unknown}). Valid groups: {sorted(group_map)}"
        )

    return modules, unknown
