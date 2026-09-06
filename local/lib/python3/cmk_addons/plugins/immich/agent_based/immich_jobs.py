import json
import re
from cmk.agent_based.v2 import AgentSection, CheckPlugin, Metric, Result, Service, State, StringTable


def parse_immich_jobs(string_table: StringTable):
    if not string_table:
        return None
    return json.loads(string_table[0][0])


agent_section_immich_jobs = AgentSection(
    name="immich_jobs",
    parse_function=parse_immich_jobs,
)


def _label(job_key: str) -> str:
    spaced = re.sub(r"([A-Z])", r" \1", job_key)
    return spaced[0].upper() + spaced[1:]


def discover_immich_jobs(section):
    if not section or "error" in section:
        return
    for job_key in section:
        yield Service(item=_label(job_key))


def check_immich_jobs(item, params, section):
    if not section:
        return
    job_key = next((k for k in section if _label(k) == item), None)
    if job_key is None:
        return

    counts = section[job_key].get("jobCounts", {})
    failed = counts.get("failed", 0)
    waiting = counts.get("waiting", 0)
    active = counts.get("active", 0)
    delayed = counts.get("delayed", 0)

    state = State.OK
    if failed > params.get("failed_crit", 0):
        state = State.CRIT
    elif waiting > params.get("waiting_warn", 100):
        state = State.WARN

    yield Result(
        state=state,
        summary=f"active={active} waiting={waiting} failed={failed} delayed={delayed}",
    )
    yield Metric("immich_jobs_failed", failed)
    yield Metric("immich_jobs_waiting", waiting)
    yield Metric("immich_jobs_active", active)
    yield Metric("immich_jobs_delayed", delayed)


check_plugin_immich_jobs = CheckPlugin(
    name="immich_jobs",
    sections=["immich_jobs"],
    service_name="Immich Job %s",
    discovery_function=discover_immich_jobs,
    check_function=check_immich_jobs,
    check_default_parameters={"failed_crit": 0, "waiting_warn": 100},
    check_ruleset_name="immich_jobs",
)
