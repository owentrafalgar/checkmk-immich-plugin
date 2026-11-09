import json
import re

from cmk.agent_based.v2 import AgentSection, CheckPlugin, Result, Service, State, StringTable


def parse_immich_version(string_table: StringTable):
    if not string_table:
        return None
    return json.loads(string_table[0][0])


agent_section_immich_version = AgentSection(
    name="immich_version",
    parse_function=parse_immich_version,
)


def _version_tuple(version: str) -> tuple[int, ...] | None:
    """'v1.2.3' / '1.2.3' / 'v1.2.3-rc.1' -> (1, 2, 3); None if unparsable."""
    match = re.match(r"v?(\d+)\.(\d+)\.(\d+)", version.strip())
    return tuple(int(p) for p in match.groups()) if match else None


def discover_immich_version(section):
    if section and "current" in section:
        yield Service()


def check_immich_version(section):
    if not section:
        return
    error_msg = section.get("error")
    if error_msg:
        yield Result(state=State.UNKNOWN, summary=f"Could not reach Immich API: {error_msg}")
        return

    current = section.get("current")
    latest = section.get("latest")
    yield Result(state=State.OK, summary=f"Version: {current}")

    if not latest:
        details = section.get("latest_error") or "Immich has not reported a release version (version check disabled?)"
        yield Result(state=State.OK, summary="Latest release unknown", details=details)
        return

    current_t, latest_t = _version_tuple(current or ""), _version_tuple(latest)
    if current_t is not None and latest_t is not None:
        update_available = latest_t > current_t
    else:
        update_available = (current or "").lstrip("v") != latest.lstrip("v")

    if update_available:
        yield Result(state=State.WARN, summary=f"Update available: {latest}")
    else:
        yield Result(state=State.OK, summary="Up to date")


check_plugin_immich_version = CheckPlugin(
    name="immich_version",
    sections=["immich_version"],
    service_name="Immich Version",
    discovery_function=discover_immich_version,
    check_function=check_immich_version,
)
