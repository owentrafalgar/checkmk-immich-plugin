from cmk.graphing.v1 import Title, graphs, metrics, perfometers

_BYTES = metrics.Unit(metrics.IECNotation("B"))
_COUNT = metrics.Unit(metrics.DecimalNotation(""), metrics.StrictPrecision(0))
_PERCENT = metrics.Unit(metrics.DecimalNotation("%"))

# --- Storage -----------------------------------------------------------------

metric_immich_storage_used_percent = metrics.Metric(
    name="immich_storage_used_percent",
    title=Title("Storage used"),
    unit=_PERCENT,
    color=metrics.Color.BLUE,
)
metric_immich_storage_used_bytes = metrics.Metric(
    name="immich_storage_used_bytes",
    title=Title("Used space"),
    unit=_BYTES,
    color=metrics.Color.BLUE,
)
metric_immich_storage_available_bytes = metrics.Metric(
    name="immich_storage_available_bytes",
    title=Title("Free space"),
    unit=_BYTES,
    color=metrics.Color.LIGHT_GREEN,
)
metric_immich_storage_size_bytes = metrics.Metric(
    name="immich_storage_size_bytes",
    title=Title("Total size"),
    unit=_BYTES,
    color=metrics.Color.BLACK,
)

graph_immich_storage = graphs.Graph(
    name="immich_storage",
    title=Title("Immich storage"),
    compound_lines=["immich_storage_used_bytes", "immich_storage_available_bytes"],
    simple_lines=["immich_storage_size_bytes"],
)

perfometer_immich_storage = perfometers.Perfometer(
    name="immich_storage_used_percent",
    focus_range=perfometers.FocusRange(perfometers.Closed(0), perfometers.Closed(100)),
    segments=["immich_storage_used_percent"],
)

# --- Job queues ---------------------------------------------------------------

metric_immich_jobs_active = metrics.Metric(
    name="immich_jobs_active",
    title=Title("Active jobs"),
    unit=_COUNT,
    color=metrics.Color.GREEN,
)
metric_immich_jobs_waiting = metrics.Metric(
    name="immich_jobs_waiting",
    title=Title("Waiting jobs"),
    unit=_COUNT,
    color=metrics.Color.YELLOW,
)
metric_immich_jobs_delayed = metrics.Metric(
    name="immich_jobs_delayed",
    title=Title("Delayed jobs"),
    unit=_COUNT,
    color=metrics.Color.ORANGE,
)
metric_immich_jobs_failed = metrics.Metric(
    name="immich_jobs_failed",
    title=Title("Failed jobs"),
    unit=_COUNT,
    color=metrics.Color.RED,
)

graph_immich_jobs = graphs.Graph(
    name="immich_jobs",
    title=Title("Immich job queue"),
    simple_lines=[
        "immich_jobs_active",
        "immich_jobs_waiting",
        "immich_jobs_delayed",
        "immich_jobs_failed",
    ],
)

perfometer_immich_jobs = perfometers.Perfometer(
    name="immich_jobs_waiting",
    focus_range=perfometers.FocusRange(perfometers.Closed(0), perfometers.Open(100)),
    segments=["immich_jobs_waiting"],
)

# --- Statistics ---------------------------------------------------------------

metric_immich_photos = metrics.Metric(
    name="immich_photos",
    title=Title("Photos"),
    unit=_COUNT,
    color=metrics.Color.BLUE,
)
metric_immich_videos = metrics.Metric(
    name="immich_videos",
    title=Title("Videos"),
    unit=_COUNT,
    color=metrics.Color.PURPLE,
)
metric_immich_usage_bytes = metrics.Metric(
    name="immich_usage_bytes",
    title=Title("Library size"),
    unit=_BYTES,
    color=metrics.Color.CYAN,
)

graph_immich_assets = graphs.Graph(
    name="immich_assets",
    title=Title("Immich assets"),
    simple_lines=["immich_photos", "immich_videos"],
)
