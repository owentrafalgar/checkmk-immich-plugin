from cmk.rulesets.v1 import Help, Title
from cmk.rulesets.v1.form_specs import (
    DefaultValue,
    Dictionary,
    DictElement,
    Integer,
    LevelDirection,
    Percentage,
    SimpleLevels,
    TimeMagnitude,
    TimeSpan,
)
from cmk.rulesets.v1.rule_specs import CheckParameters, HostAndItemCondition, HostCondition, Topic


def _migrate_fixed_levels(value: object) -> object:
    """Convert plain (warn, crit) tuples from older plugin versions."""
    if isinstance(value, tuple) and len(value) == 2 and not isinstance(value[0], str):
        return ("fixed", value)
    return value


def _migrate_jobs(value: object) -> dict:
    """Convert the old failed_crit/waiting_warn keys to SimpleLevels."""
    if not isinstance(value, dict):
        return {}
    value = dict(value)
    if "failed_crit" in value:
        # Old semantics: CRIT if failed > failed_crit
        crit = value.pop("failed_crit") + 1
        value.setdefault("failed", ("fixed", (crit, crit)))
    if "waiting_warn" in value:
        # Old semantics: WARN if waiting > waiting_warn, no CRIT
        warn = value.pop("waiting_warn") + 1
        value.setdefault("waiting", ("fixed", (warn, max(warn, 1000))))
    return value


rule_spec_immich_storage = CheckParameters(
    name="immich_storage",
    title=Title("Immich storage usage"),
    topic=Topic.APPLICATIONS,
    parameter_form=lambda: Dictionary(
        elements={
            "levels": DictElement(
                parameter_form=SimpleLevels(
                    title=Title("Levels for storage usage"),
                    level_direction=LevelDirection.UPPER,
                    form_spec_template=Percentage(),
                    prefill_fixed_levels=DefaultValue((80.0, 90.0)),
                    migrate=_migrate_fixed_levels,
                )
            ),
        }
    ),
    condition=HostCondition(),
)

rule_spec_immich_jobs = CheckParameters(
    name="immich_jobs",
    title=Title("Immich job queues"),
    topic=Topic.APPLICATIONS,
    parameter_form=lambda: Dictionary(
        migrate=_migrate_jobs,
        elements={
            "failed": DictElement(
                parameter_form=SimpleLevels(
                    title=Title("Levels for failed jobs"),
                    help_text=Help("Thresholds apply to the number of failed jobs in the queue."),
                    level_direction=LevelDirection.UPPER,
                    form_spec_template=Integer(),
                    prefill_fixed_levels=DefaultValue((1, 10)),
                )
            ),
            "waiting": DictElement(
                parameter_form=SimpleLevels(
                    title=Title("Levels for waiting jobs"),
                    help_text=Help(
                        "By default the number of waiting jobs is not alerted on: long queues are"
                        " normal after large imports or when a job is run for all assets."
                        " Stalled and long paused queues are detected separately."
                    ),
                    level_direction=LevelDirection.UPPER,
                    form_spec_template=Integer(),
                    prefill_fixed_levels=DefaultValue((100, 1000)),
                )
            ),
            "stalled": DictElement(
                parameter_form=SimpleLevels(
                    title=Title("Levels for stalled queues"),
                    help_text=Help(
                        "How long jobs may be waiting while no job of the queue is active and the"
                        " queue is not paused."
                    ),
                    level_direction=LevelDirection.UPPER,
                    form_spec_template=TimeSpan(
                        displayed_magnitudes=[TimeMagnitude.HOUR, TimeMagnitude.MINUTE]
                    ),
                    prefill_fixed_levels=DefaultValue((1800.0, 7200.0)),
                )
            ),
            "paused": DictElement(
                parameter_form=SimpleLevels(
                    title=Title("Levels for paused queues"),
                    help_text=Help("How long a queue may stay paused while jobs are waiting."),
                    level_direction=LevelDirection.UPPER,
                    form_spec_template=TimeSpan(
                        displayed_magnitudes=[TimeMagnitude.DAY, TimeMagnitude.HOUR]
                    ),
                    prefill_fixed_levels=DefaultValue((86400.0, 604800.0)),
                )
            ),
        },
    ),
    condition=HostAndItemCondition(item_title=Title("Queue")),
)
