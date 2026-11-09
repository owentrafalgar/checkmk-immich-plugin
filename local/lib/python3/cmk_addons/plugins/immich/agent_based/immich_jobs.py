import json
import re

from cmk.agent_based.v2 import (
    AgentSection,
    CheckPlugin,
    Metric,
    Result,
    Service,
    State,
    StringTable,
    check_levels,
)


def parse_immich_jobs(string_table: StringTable):
    if not string_table:
        return None
    return json.loads(string_table[0][0])


agent_section_immich_jobs = AgentSection(
    name="immich_jobs",
    parse_function=parse_immich_jobs,
)


def _label(queue_name: str) -> str:
    """thumbnailGeneration -> Thumbnail Generation"""
    spaced = re.sub(r"([A-Z])", r" \1", queue_name)
    return spaced[0].upper() + spaced[1:]


def discover_immich_jobs(section):
    if not section or "error" in section:
        return
    for queue_name in section:
        yield Service(item=_label(queue_name))


def check_immich_jobs(item, params, section):
    if not section:
        return
    error_msg = section.get("error")
    if error_msg:
        yield Result(state=State.UNKNOWN, summary=f"Could not reach Immich API: {error_msg}")
        return

    queue_name = next((k for k in section if _label(k) == item), None)
    if queue_name is None:
        # Queue no longer reported by Immich -> Checkmk reports "item not found"
        return
    queue = section[queue_name]

    yield from check_levels(
        queue.get("failed", 0),
        levels_upper=params.get("failed"),
        metric_name="immich_jobs_failed",
        render_func=str,
        label="Failed",
    )
    yield from check_levels(
        queue.get("waiting", 0),
        levels_upper=params.get("waiting"),
        metric_name="immich_jobs_waiting",
        render_func=str,
        label="Waiting",
    )

    active = queue.get("active", 0)
    delayed = queue.get("delayed", 0)
    yield Result(state=State.OK, summary=f"Active: {active}, Delayed: {delayed}")
    yield Metric("immich_jobs_active", active)
    yield Metric("immich_jobs_delayed", delayed)

    if queue.get("isPaused"):
        yield Result(state=State.OK, summary="Queue is paused")


check_plugin_immich_jobs = CheckPlugin(
    name="immich_jobs",
    sections=["immich_jobs"],
    service_name="Immich Job %s",
    discovery_function=discover_immich_jobs,
    check_function=check_immich_jobs,
    check_default_parameters={
        "failed": ("fixed", (1, 10)),
        "waiting": ("fixed", (100, 1000)),
    },
    check_ruleset_name="immich_jobs",
)
