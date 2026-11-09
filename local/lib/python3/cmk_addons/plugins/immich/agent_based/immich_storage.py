import json

from cmk.agent_based.v2 import (
    AgentSection,
    CheckPlugin,
    Metric,
    Result,
    Service,
    State,
    StringTable,
    check_levels,
    render,
)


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

    yield from check_levels(
        section["diskUsagePercentage"],
        levels_upper=params["levels"],
        metric_name="immich_storage_used_percent",
        render_func=render.percent,
        label="Used",
        boundaries=(0.0, 100.0),
    )

    used = section.get("diskUseRaw")
    size = section.get("diskSizeRaw")
    avail = section.get("diskAvailableRaw")
    if used is None or size is None or avail is None:
        # Very old Immich versions without the *Raw fields
        yield Result(
            state=State.OK,
            summary=f"{section.get('diskAvailable')} free of {section.get('diskSize')}",
        )
        return

    yield Result(
        state=State.OK,
        summary=f"{render.bytes(used)} of {render.bytes(size)}, {render.bytes(avail)} free",
    )
    yield Metric("immich_storage_used_bytes", used, boundaries=(0, size))
    yield Metric("immich_storage_size_bytes", size)
    yield Metric("immich_storage_available_bytes", avail)


check_plugin_immich_storage = CheckPlugin(
    name="immich_storage",
    sections=["immich_storage"],
    service_name="Immich Storage",
    discovery_function=discover_immich_storage,
    check_function=check_immich_storage,
    check_default_parameters={"levels": ("fixed", (80.0, 90.0))},
    check_ruleset_name="immich_storage",
)
