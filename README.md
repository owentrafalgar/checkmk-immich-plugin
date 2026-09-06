# checkmk-immich-plugin

A Checkmk special agent plugin for monitoring [Immich](https://immich.app/) instances via
its REST API.

## What it monitors

- **Immich Storage** - disk usage percentage, available/total space (configurable thresholds)
- **Immich Job \<name\>** - one service per background job queue (thumbnail generation,
  metadata extraction, facial recognition, etc.), reporting active/waiting/failed/delayed
  counts (configurable failed/waiting thresholds)
- **Immich Version** - compares the running version against the latest available release
- **Immich Statistics** - total photo/video counts and storage usage

## Installation

1. Download the `.mkp` file from the [Releases](../../releases) page.
2. In Checkmk: **Setup -> Extension packages -> Upload package**, select the `.mkp` file.
3. Set up the special agent: **Setup -> Agents -> Other integrations -> Immich**, create a
   rule with your Immich instance's hostname/IP, port (default 2283), protocol, and API key.
4. Run **Service discovery** on the host.

## Requirements

- Checkmk >= 2.5.0p12
- An Immich API key (Immich -> Account Settings -> API Keys)

## Structure

    local/lib/python3/cmk_addons/plugins/immich/
    ├── agent_based/
    │   ├── immich_storage.py
    │   ├── immich_jobs.py
    │   ├── immich_version.py
    │   └── immich_statistics.py
    ├── rulesets/
    │   ├── special_agent.py         # WATO rule: host/port/protocol/API key
    │   └── check_parameters.py      # WATO rules: storage and job thresholds
    ├── server_side_calls/
    │   └── special_agent.py         # builds the agent command line from the WATO rule
    └── libexec/
        └── agent_immich             # the actual special agent script (pure Python, stdlib only)

## Building the .mkp yourself

Copy the `local/` directory into a running Checkmk site under
`~/local/lib/python3/cmk_addons/plugins/immich/`, then inside the site:

    mkp template immich > manifest.json
    # edit manifest.json (author, description, version, etc.)
    mkp package manifest.json

## License

MIT
