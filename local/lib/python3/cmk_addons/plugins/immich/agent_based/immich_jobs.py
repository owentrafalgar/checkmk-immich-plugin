import json
import re
import time
from collections.abc import MutableMapping
from typing import Any

from cmk.agent_based.v2 import (
    AgentSection,
    CheckPlugin,
    Metric,
    Result,
    Service,
    State,
    StringTable,
    check_levels,
    get_value_store,
    render,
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


def _duration(value_store: MutableMapping[str, Any], key: str, condition: bool, now: float) -> float | None:
    """Seconds the condition has been true without interruption, None if it is false.

    The start time is kept in the value store, so the duration survives check cycles.
    """
    if not condition:
        value_store.pop(key, None)
        return None
    since = value_store.setdefault(key, now)
    return max(0.0, now - since)


def _check_immich_jobs(item, params, section, value_store, now):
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

    waiting = queue.get("waiting", 0)
    active = queue.get("active", 0)
    delayed = queue.get("delayed", 0)
    paused = bool(queue.get("isPaused"))

    yield from check_levels(
        queue.get("failed", 0),
        levels_upper=params.get("failed"),
        metric_name="immich_jobs_failed",
        render_func=str,
        label="Failed",
    )
    # A long queue alone is normal (large imports, "run all" jobs, model changes), so the
    # waiting count has no levels by default. Problems are detected as stalled or long
    # paused queues below.
    yield from check_levels(
        waiting,
        levels_upper=params.get("waiting", ("no_levels", None)),
        metric_name="immich_jobs_waiting",
        render_func=str,
        label="Waiting",
    )

    yield Result(state=State.OK, summary=f"Active: {active}, Delayed: {delayed}")
    yield Metric("immich_jobs_active", active)
    yield Metric("immich_jobs_delayed", delayed)

    # Stalled: jobs are waiting, nothing is being processed and the queue is not paused.
    stalled_for = _duration(value_store, "stalled_since", waiting > 0 and active == 0 and not paused, now)
    if stalled_for is not None:
        yield from check_levels(
            stalled_for,
            levels_upper=params.get("stalled"),
            render_func=render.timespan,
            label="Stalled (jobs waiting, none active) for",
        )

    paused_for = _duration(value_store, "paused_since", paused and waiting > 0, now)
    if paused:
        if paused_for is None:
            yield Result(state=State.OK, summary="Queue is paused")
        else:
            yield from check_levels(
                paused_for,
                levels_upper=params.get("paused"),
                render_func=render.timespan,
                label="Queue is paused with jobs waiting for",
            )


def check_immich_jobs(item, params, section):
    yield from _check_immich_jobs(item, params, section, get_value_store(), time.time())


check_plugin_immich_jobs = CheckPlugin(
    name="immich_jobs",
    sections=["immich_jobs"],
    service_name="Immich Job %s",
    discovery_function=discover_immich_jobs,
    check_function=check_immich_jobs,
    check_default_parameters={
        "failed": ("fixed", (1, 10)),
        "waiting": ("no_levels", None),
        "stalled": ("fixed", (1800.0, 7200.0)),
        "paused": ("fixed", (86400.0, 604800.0)),
    },
    check_ruleset_name="immich_jobs",
)
