import json
from cmk.agent_based.v2 import AgentSection, CheckPlugin, Metric, Result, Service, State, StringTable


def parse_immich_storage(string_table: StringTable):
    if not string_table:
        return None
    return json.loads(string_table[0][0])


agent_section_immich_storage = AgentSection(
    name="immich_storage",
    parse_function=parse_immich_storage,
)


def discover_immich_storage(section):
    if section and "diskUsagePercentage" in section:
        yield Service()


def check_immich_storage(params, section):
    if not section:
        return
    error_msg = section.get("error")
    if error_msg:
        yield Result(state=State.UNKNOWN, summary=f"Could not reach Immich API: {error_msg}")
        return

    pct = section["diskUsagePercentage"]
    avail = section["diskAvailable"]
    size = section["diskSize"]
    warn, crit = params["levels"]

    state = State.OK
    if pct >= crit:
        state = State.CRIT
    elif pct >= warn:
        state = State.WARN

    yield Result(state=state, summary=f"{pct}% used, {avail} free of {size}")
    yield Metric("immich_storage_used_percent", pct, levels=(warn, crit))


check_plugin_immich_storage = CheckPlugin(
    name="immich_storage",
    sections=["immich_storage"],
    service_name="Immich Storage",
    discovery_function=discover_immich_storage,
    check_function=check_immich_storage,
    check_default_parameters={"levels": (80.0, 90.0)},
    check_ruleset_name="immich_storage",
)
