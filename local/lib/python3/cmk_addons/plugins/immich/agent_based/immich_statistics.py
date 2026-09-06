import json
from cmk.agent_based.v2 import AgentSection, CheckPlugin, Metric, Result, Service, State, StringTable, render


def parse_immich_statistics(string_table: StringTable):
    if not string_table:
        return None
    return json.loads(string_table[0][0])


agent_section_immich_statistics = AgentSection(
    name="immich_statistics",
    parse_function=parse_immich_statistics,
)


def discover_immich_statistics(section):
    if section and "photos" in section:
        yield Service()


def check_immich_statistics(section):
    if not section:
        return
    error_msg = section.get("error")
    if error_msg:
        yield Result(state=State.UNKNOWN, summary=f"Could not reach Immich API: {error_msg}")
        return

    photos = section.get("photos", 0)
    videos = section.get("videos", 0)
    usage_bytes = section.get("usage", 0)

    yield Result(
        state=State.OK,
        summary=f"{photos} photos, {videos} videos, {render.bytes(usage_bytes)} total",
    )
    yield Metric("immich_photos", photos)
    yield Metric("immich_videos", videos)
    yield Metric("immich_usage_bytes", usage_bytes)


check_plugin_immich_statistics = CheckPlugin(
    name="immich_statistics",
    sections=["immich_statistics"],
    service_name="Immich Statistics",
    discovery_function=discover_immich_statistics,
    check_function=check_immich_statistics,
)
