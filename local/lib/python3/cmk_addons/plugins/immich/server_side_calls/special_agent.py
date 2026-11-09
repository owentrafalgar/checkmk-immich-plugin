from collections.abc import Iterable

from pydantic import BaseModel

from cmk.server_side_calls.v1 import HostConfig, Secret, SpecialAgentCommand, SpecialAgentConfig


class Params(BaseModel):
    hostname: str | None = None
    port: int = 2283
    protocol: str = "http"
    api_key: Secret
    no_cert_check: bool = False


def _target(params: Params, host_config: HostConfig) -> str:
    if params.hostname:
        return params.hostname
    try:
        return host_config.primary_ip_config.address
    except ValueError:
        # Host has no IP address configured (e.g. "No IP" address family)
        return host_config.name


def _commands(params: Params, host_config: HostConfig) -> Iterable[SpecialAgentCommand]:
    args: list[str | Secret] = [
        _target(params, host_config),
        "--port", str(params.port),
        "--protocol", params.protocol,
        # Passing the Secret object (not .unsafe()) makes Checkmk hand over a
        # password store reference instead of the plain-text key.
        "--api-key-id", params.api_key,
    ]
    if params.no_cert_check:
        args.append("--no-cert-check")
    yield SpecialAgentCommand(command_arguments=args)


special_agent_immich = SpecialAgentConfig(
    name="immich",
    parameter_parser=Params.model_validate,
    commands_function=_commands,
)
