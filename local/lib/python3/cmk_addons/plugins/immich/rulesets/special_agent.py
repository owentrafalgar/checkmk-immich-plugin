from cmk.rulesets.v1 import Help, Title
from cmk.rulesets.v1.form_specs import (
    BooleanChoice,
    DefaultValue,
    Dictionary,
    DictElement,
    Integer,
    Password,
    SingleChoice,
    SingleChoiceElement,
    String,
    migrate_to_password,
    validators,
)
from cmk.rulesets.v1.rule_specs import SpecialAgent, Topic


def _parameter_form() -> Dictionary:
    return Dictionary(
        help_text=Help(
            "Monitors an Immich server via its REST API. The API key needs the permissions "
            "server.storage, server.statistics, server.about, server.versionCheck and "
            "queue.read (or job.read on older servers). Statistics and queues are "
            "admin-only endpoints, so the key must belong to an admin user."
        ),
        elements={
            "hostname": DictElement(
                parameter_form=String(
                    title=Title("Hostname or IP address"),
                    help_text=Help("If not set, the IP address of the Checkmk host is used."),
                )
            ),
            "port": DictElement(
                parameter_form=Integer(
                    title=Title("Port"),
                    prefill=DefaultValue(2283),
                    custom_validate=(validators.NetworkPort(),),
                )
            ),
            "protocol": DictElement(
                parameter_form=SingleChoice(
                    title=Title("Protocol"),
                    elements=[
                        SingleChoiceElement(name="http", title=Title("HTTP")),
                        SingleChoiceElement(name="https", title=Title("HTTPS")),
                    ],
                    prefill=DefaultValue("http"),
                )
            ),
            "api_key": DictElement(
                required=True,
                parameter_form=Password(
                    title=Title("API key"),
                    migrate=migrate_to_password,
                ),
            ),
            "no_cert_check": DictElement(
                parameter_form=BooleanChoice(
                    title=Title("Disable SSL certificate verification"),
                    prefill=DefaultValue(False),
                )
            ),
        },
    )


rule_spec_immich = SpecialAgent(
    name="immich",
    title=Title("Immich"),
    topic=Topic.APPLICATIONS,
    parameter_form=_parameter_form,
)
