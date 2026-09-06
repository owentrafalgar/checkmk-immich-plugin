from collections.abc import Iterable

from pydantic import BaseModel

from cmk.server_side_calls.v1 import HostConfig, Secret, SpecialAgentCommand, SpecialAgentConfig


class Params(BaseModel):
    hostname: str | None = None
    port: int = 2283
    protocol: str = "http"
    api_key: Secret
    no_cert_check: bool = False


def _commands(params: Params, host_config: HostConfig) -> Iterable[SpecialAgentCommand]:
    target = params.hostname or host_config.name
    args: list = [
        target,
        "--port", str(params.port),
        "--protocol", params.protocol,
        "--api-key", params.api_key.unsafe(),
    ]
    if params.no_cert_check:
        args.append("--no-cert-check")
    yield SpecialAgentCommand(command_arguments=args)


special_agent_immich = SpecialAgentConfig(
    name="immich",
    parameter_parser=Params.model_validate,
    commands_function=_commands,
)
