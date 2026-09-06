from cmk.rulesets.v1 import Title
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
)
from cmk.rulesets.v1.rule_specs import SpecialAgent, Topic


def _parameter_form() -> Dictionary:
    return Dictionary(
        elements={
            "hostname": DictElement(
                parameter_form=String(
                    title=Title("Hostname or IP address"),
                    help_text=Title("If not set, the Checkmk host name/IP is used."),
                )
            ),
            "port": DictElement(
                parameter_form=Integer(title=Title("Port"), prefill=DefaultValue(2283))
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
        }
    )


rule_spec_immich = SpecialAgent(
    name="immich",
    title=Title("Immich"),
    topic=Topic.APPLICATIONS,
    parameter_form=_parameter_form,
)
