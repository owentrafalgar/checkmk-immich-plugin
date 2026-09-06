from cmk.rulesets.v1 import Title
from cmk.rulesets.v1.form_specs import DefaultValue, Dictionary, DictElement, Integer, Percentage, SimpleLevels, LevelDirection
from cmk.rulesets.v1.rule_specs import CheckParameters, HostCondition, Topic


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
        elements={
            "failed_crit": DictElement(
                parameter_form=Integer(title=Title("Failed jobs (critical at)"), prefill=DefaultValue(0))
            ),
            "waiting_warn": DictElement(
                parameter_form=Integer(title=Title("Waiting jobs (warning at)"), prefill=DefaultValue(100))
            ),
        }
    ),
    condition=HostCondition(),
)
