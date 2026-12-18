# Immich monitoring for Checkmk

A Checkmk special agent that monitors a self-hosted [Immich](https://immich.app/) photo
server through its REST API: storage usage, background job queues, available updates and
library statistics. Graphs and perfometers are included.

No agent is needed on the Immich host. Checkmk queries the Immich API directly with an
API key, so it works with any Immich installation: Docker / Docker Compose (the officially
recommended setup), Kubernetes or bare metal.

## Services

| Service | What it shows | Default state logic |
|---|---|---|
| **Immich Storage** | Disk usage of the Immich library volume in % and bytes (used / free / total) | WARN at 80 %, CRIT at 90 % |
| **Immich Job \<queue\>** | One service per background queue (Thumbnail Generation, Metadata Extraction, Facial Recognition, Smart Search, ...): active, waiting, delayed and failed jobs, paused state | Failed: WARN at 1, CRIT at 10. Stalled (jobs waiting, none active, not paused): WARN after 30 min, CRIT after 2 h. Paused with jobs waiting: WARN after 1 day, CRIT after 7 days. The number of waiting jobs is not alerted on by default |
| **Immich Version** | Running version and the latest release reported by Immich's built-in version check | WARN if a newer release is available |
| **Immich Statistics** | Number of photos and videos, total library size | Always OK (informational, with metrics) |

Example output:

    Immich Storage                  Used: 62.46%, 312 GiB of 500 GiB, 188 GiB free
    Immich Job Thumbnail Generation Failed: 0, Waiting: 0, Active: 0, Delayed: 0
    Immich Version                  Version: v3.4.2, Up to date
    Immich Statistics               12749 photos, 290 videos, 85.8 GiB total

If the Immich API is unreachable or the API key is rejected, the services go UNKNOWN and
show the error (for example `HTTP 401 Unauthorized`).

## Screenshots

Services (excerpt; there is one job service per queue, 19 on Immich 3.4):

![Immich services in Checkmk](docs/screenshots/services.png)

Storage graphs:

![Immich storage graphs](docs/screenshots/graph.png)

Special agent rule:

![Immich special agent rule](docs/screenshots/rule.png)

## Requirements

- Checkmk **2.5.0p12** or newer (Community and commercial editions). The agent uses the
  `cmk.password_store` API introduced in 2.5.0.
- Immich **2.4** or newer recommended. The plugin uses `GET /api/queues`; older servers
  automatically fall back to the deprecated `GET /api/jobs`.
- Tested with Immich v3.3, v3.4 and v4.0 on Checkmk 2.5.0p18, 2.5.0p22 and 2.5.0p24.
  Immich v4 works without changes: all endpoints and response fields the plugin uses are
  unchanged in the v4 API, and all 19 v4 job queues are discovered.

## Installation

1. Download the `.mkp` file from the Checkmk Exchange or from the
   [GitHub releases](https://github.com/owentrafalgar/checkmk-immich-plugin/releases).
2. Install it as the site user on the command line:

       mkp add immich-<version>.mkp
       mkp enable immich <version>

   Or, if your edition offers it, upload it in the GUI under
   **Setup > Maintenance > Extension packages**.
3. Activate changes.

## Configuration

### 1. Create an API key in Immich

Log in to Immich as an **administrator**, open **Account Settings > API Keys > New API
Key** and grant at least these permissions:

| Permission | Used for |
|---|---|
| `server.storage` | Immich Storage |
| `server.statistics` | Immich Statistics (admin only) |
| `server.about` | Immich Version (running version) |
| `server.versionCheck` | Immich Version (latest release) |
| `queue.read` | Immich Job services (admin only; `job.read` on Immich < 2.4) |

### 2. Create the special agent rule

Go to **Setup > Agents > Other integrations > Immich** and create a rule for the Checkmk
host that represents your Immich server:

| Field | Description |
|---|---|
| Hostname or IP address | Address of the Immich server. If empty, the IP address of the Checkmk host is used. |
| Port | Immich port, default `2283` |
| Protocol | `http` or `https` |
| API key | The key from step 1. It can be taken from the Checkmk password store. |
| Disable SSL certificate verification | For HTTPS with self-signed certificates |

The API key is handed to the agent as a reference to the Checkmk password store, so it
never appears in plain text on the command line or in the process list.

**Immich in Docker:** The Checkmk server must be able to reach the Immich API, i.e. the
port published by the `immich-server` container (default `2283`) on the Docker host. If
Immich is behind a reverse proxy, enter the proxy's hostname with protocol `https` and
port `443` instead. If you already monitor your Docker host with Checkmk's Docker
integration, you can attach the rule to the piggyback host of the `immich_server`
container. Piggyback hosts usually have no IP address, so fill in the **Hostname or IP
address** field in that case.

### 3. Discover services

Run a service discovery on the host and activate changes.

### Adjusting thresholds

Under **Setup > Services > Service monitoring rules** you find:

- **Immich storage usage** - levels for disk usage in %
- **Immich job queues** - levels for failed jobs, for how long a queue may be stalled
  or paused, and optional levels for the number of waiting jobs. Use the **Queue**
  condition to set different levels for individual queues.

Long queues are normal in Immich: a large upload, running a job for all assets or changing
the machine learning model can queue tens of thousands of jobs that take hours to finish.
That is why the plugin does not alert on the queue length by default, but on queues that
stop making progress: jobs are waiting, none is active and the queue is not paused. A
queue that has been paused for a long time while jobs are waiting is reported as well.

## Troubleshooting

Show the raw agent output as the site user:

    cmk -d <hostname>

Each section (`<<<immich_storage>>>`, `<<<immich_jobs>>>`, ...) contains one line of
JSON. An `{"error": ...}` entry shows what went wrong:

| Error | Cause |
|---|---|
| `HTTP 401 Unauthorized` | API key is wrong or was deleted |
| `HTTP 403 Forbidden` | API key lacks a permission (see table above) or does not belong to an admin |
| Connection refused / timed out | Wrong address, port or protocol |

**"Latest release unknown"** in Immich Version means Immich has not reported a release
version, usually because the version check is disabled in the Immich server settings.
Note that Immich refreshes this information on its own schedule, so a new release may
show up with a delay of a few days.

## Upgrading from 1.1.x

Version 1.2.0 no longer alerts on the number of waiting jobs by default; stalled and long
paused queues are reported instead. If you want the old behaviour, set **Levels for
waiting jobs** in the **Immich job queues** rule (for example 100 / 1000). Existing rules
keep working unchanged.

## Upgrading from 1.0.x

Version 1.1.0 changed the format of the threshold rules. Existing rules are migrated
automatically and service names are unchanged, so no rediscovery is needed. The default
for failed jobs changed from CRIT at the first failed job to WARN at 1 / CRIT at 10.

## Changelog

### 1.2.0

- Job queues: no default levels on the number of waiting jobs any more; long queues after
  imports or "run all" jobs no longer raise alerts
- Job queues: new detection of stalled queues (jobs waiting, none active, not paused;
  default WARN after 30 min, CRIT after 2 h) and of queues paused with jobs waiting
  (default WARN after 1 day, CRIT after 7 days), both configurable per queue

### 1.1.0

- Storage: custom threshold rules no longer crash the check; used/free/total in bytes
- Job queues: new `/api/queues` endpoint with fallback, per-queue thresholds, API errors
  as UNKNOWN, paused queues shown
- Version: no false WARN when the version check is disabled or the running version is
  newer than the reported release
- API key passed via the Checkmk password store instead of plain text
- Graphs and perfometers for all metrics

### 1.0.1

- Initial release

## Development

    local/lib/python3/cmk_addons/plugins/immich/
    ├── agent_based/           # section parsing and check plugins
    ├── graphing/              # metrics, graphs and perfometers
    ├── libexec/agent_immich   # the special agent (Python, stdlib + cmk.password_store)
    ├── rulesets/              # rules for the special agent and the thresholds
    └── server_side_calls/     # builds the agent command line from the rule

Run the agent manually as the site user:

    ~/local/lib/python3/cmk_addons/plugins/immich/libexec/agent_immich \
        immich.example.com --port 2283 --api-key <KEY>

To build the package, copy `local/lib/python3/cmk_addons/plugins/immich/` into
`~/local/lib/python3/cmk_addons/plugins/immich/` of a Checkmk site, then:

    mkp template immich > manifest
    # edit manifest (version, author, description, ...)
    mkp package manifest

## License

GNU General Public License v2.0, see [LICENSE](LICENSE). The plugin uses the
Checkmk plug-in APIs, which are licensed under GPL v2.
