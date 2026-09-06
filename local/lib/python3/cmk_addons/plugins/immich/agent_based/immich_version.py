import json
from cmk.agent_based.v2 import AgentSection, CheckPlugin, Result, Service, State, StringTable


def parse_immich_version(string_table: StringTable):
    if not string_table:
        return None
    return json.loads(string_table[0][0])


agent_section_immich_version = AgentSection(
    name="immich_version",
    parse_function=parse_immich_version,
)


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

    if current == latest:
        yield Result(state=State.OK, summary=f"Running latest version {current}")
    else:
        yield Result(state=State.WARN, summary=f"Update available: {current} -> {latest}")


check_plugin_immich_version = CheckPlugin(
    name="immich_version",
    sections=["immich_version"],
    service_name="Immich Version",
    discovery_function=discover_immich_version,
    check_function=check_immich_version,
)
