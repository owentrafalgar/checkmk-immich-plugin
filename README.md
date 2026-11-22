# checkmk-immich-plugin

A Checkmk special agent plugin for monitoring [Immich](https://immich.app/) instances via
its REST API.

## What it monitors

- **Immich Storage** - disk usage percentage plus used/free/total bytes
  (configurable thresholds, default WARN 80 % / CRIT 90 %)
- **Immich Job \<name\>** - one service per background queue (thumbnail generation,
  metadata extraction, facial recognition, etc.), reporting active/waiting/failed/delayed
  counts and whether the queue is paused (configurable thresholds per queue,
  defaults: failed WARN 1 / CRIT 10, waiting WARN 100 / CRIT 1000)
- **Immich Version** - running version vs. latest release reported by Immich's own
  version check (WARN if an update is available)
- **Immich Statistics** - total photo/video counts and library size

Graphs and perfometers are included for all metrics.

## Requirements

- Checkmk >= 2.5.0p12 (the agent uses the `cmk.password_store` API introduced in 2.5.0)
- Immich >= 2.4 recommended (uses `GET /api/queues`; older servers fall back to the
  deprecated `GET /api/jobs`). Tested against Immich v3.3 and v3.4 (Checkmk 2.5.0p18).
- An Immich API key of an **admin** user (Immich -> Account Settings -> API Keys) with
  at least these permissions:
  `server.storage`, `server.statistics`, `server.about`, `server.versionCheck`,
  `queue.read` (or `job.read` for Immich < 2.4)

## Installation

1. Build the `.mkp` (see below) or download it from the Releases page, if available.
2. In Checkmk: **Setup -> Extension packages -> Upload package**, select the `.mkp` file.
3. Set up the special agent: **Setup -> Agents -> Other integrations -> Immich**, create a
   rule with your Immich instance's hostname/IP (defaults to the host's IP address),
   port (default 2283), protocol, and API key.
4. Run **Service discovery** on the host.

Thresholds can be adjusted under **Setup -> Services -> Service monitoring rules ->
Immich storage usage / Immich job queues**.

The API key is passed to the agent as a reference to the Checkmk password store, so it
does not show up in the process list.

## Structure

    local/lib/python3/cmk_addons/plugins/immich/
    ├── agent_based/
    │   ├── immich_storage.py
    │   ├── immich_jobs.py
    │   ├── immich_version.py
    │   └── immich_statistics.py
    ├── graphing/
    │   └── immich.py                # metric, graph and perfometer definitions
    ├── rulesets/
    │   ├── special_agent.py         # rule: host/port/protocol/API key
    │   └── check_parameters.py      # rules: storage and job thresholds
    ├── server_side_calls/
    │   └── special_agent.py         # builds the agent command line from the rule
    └── libexec/
        └── agent_immich             # the special agent script (Python, stdlib + cmk.password_store)

## Testing the agent manually

Inside the Checkmk site:

    ~/local/lib/python3/cmk_addons/plugins/immich/libexec/agent_immich \
        immich.example.com --port 2283 --api-key <KEY>

Or show the full command line Checkmk uses (API key masked):

    cmk -D <hostname>

## Building the .mkp yourself

Copy the `local/` directory into a running Checkmk site under
`~/local/lib/python3/cmk_addons/plugins/immich/`, then inside the site:

    mkp template immich > manifest.json
    # edit manifest.json (author, description, version, etc.)
    mkp package manifest.json

## License

MIT
