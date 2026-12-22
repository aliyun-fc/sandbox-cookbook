"""metrics"""

from datetime import UTC, datetime, timedelta

from alibabacloud_sandbox20260820 import models
from alibabacloud_sandbox20260820.client import Client
from alibabacloud_tea_openapi.models import Config
from runtime import main, need, region, require


def client(cfg):
    site = region(cfg)
    return Client(
        Config(
            access_key_id=cfg["ALIBABA_CLOUD_ACCESS_KEY_ID"],
            access_key_secret=cfg["ALIBABA_CLOUD_ACCESS_KEY_SECRET"],
            security_token=cfg.get("ALIBABA_CLOUD_SECURITY_TOKEN"),
            region_id=site,
            endpoint=f"sandbox.{site}.aliyuncs.com",
            connect_timeout=10000,
            read_timeout=30000,
        )
    )


def window(end, length):
    def iso(t):
        return t.strftime("%Y-%m-%dT%H:%M:%SZ")

    return {"start_time": iso(end - length), "end_time": iso(end)}


def queries(cfg):
    now = datetime.now(UTC).replace(second=0, microsecond=0)
    hour = now.replace(minute=0)
    midnight = (hour + timedelta(hours=8)).replace(hour=0) - timedelta(hours=8)
    team = {"team_id": cfg.get("SANDBOX_TEAM_ID")}
    template = dict(team, template_id=cfg.get("TEMPLATE_ID"))
    trend = window(now.replace(minute=now.minute // 5 * 5), timedelta(minutes=30))
    day = window(hour, timedelta(days=1))
    result = {}

    def metric(key, names, **opts):
        result[key] = models.GetMetricDataRequest(
            metric_names=names.split(),
            period=300 if "start_time" in opts else 60,
            **opts,
        )

    resource = "cpuUsedCores memoryUsedBytes"
    metric("account", resource)
    metric("count", "sandboxCount", **team, group_by=["templateID", "state"])
    metric("trend", resource, **team, **trend)
    metric(
        "creation",
        "createSuccessRate createLatencyP95 startRatePerSecond",
        **team,
        **trend,
        group_by=["templateID"],
    )
    metric(
        "instance",
        "containerCPUPercentAvg containerCPUPercentMax containerMemPercentAvg containerMemPercentMax",
        **template,
        **trend,
        sandbox_id=cfg.get("SANDBOX_ID"),
    )
    for scope in ("account", "team"):
        labels = " ".join(
            scope + k + "Quota" + v
            for k in ("CPU", "Memory", "Instance")
            for v in ("Usage", "Ratio")
        )
        metric(
            scope + "-quota",
            labels,
            **trend,
            **(dict(team, group_by=["teamID"]) if scope == "team" else {}),
        )

    def usage(key, names, period="All", **opts):
        result[key] = models.GetResourceUsageRequest(
            usage_names=names.split(), granularity=period, **opts
        )

    usage(
        "day",
        "activeVCPU activeMemory totalDisk",
        **team,
        **window(midnight, timedelta(days=1)),
    )
    usage(
        "hour",
        "activeVCPU lightHibernationVCPU",
        "Hour",
        **template,
        **window(hour, timedelta(hours=2)),
    )
    usage(
        "qos",
        "activeMemory lightHibernationMemory",
        "Day",
        group_by=["sandboxPlan"],
        **window(midnight, timedelta(days=2)),
    )
    usage("disk", "totalDisk deepHibernationDisk", **template, **day)
    usage("cache", "totalDisk templateCacheDisk snapshotDisk", **template, **day)
    usage(
        "snapshot",
        "snapshotDisk",
        **team,
        **day,
        snapshot_id=cfg.get("SNAPSHOT_ID"),
        group_by=["snapshotID"],
    )
    return result


def selected(cfg):
    key = cfg.get("QUERY", "all")
    options = queries(cfg)
    require(key == "all" or key in options, "Unknown QUERY")
    return options if key == "all" else {key: options[key]}


def validate(cfg):
    need(cfg, "ALIBABA_CLOUD_ACCESS_KEY_ID", "ALIBABA_CLOUD_ACCESS_KEY_SECRET")
    region(cfg)
    for key in selected(cfg):
        if key not in ("account", "account-quota", "qos"):
            need(cfg, "SANDBOX_TEAM_ID")
        if key in ("instance", "hour", "disk", "cache"):
            need(cfg, "TEMPLATE_ID")
        if key == "instance":
            need(cfg, "SANDBOX_ID")
        if key == "snapshot":
            need(cfg, "SNAPSHOT_ID")


def check():
    plans = queries({})
    require(
        len(plans) == 13
        and plans["trend"].period == 300
        and plans["snapshot"].group_by == ["snapshotID"],
        "Invalid metric plan",
    )
    for req in plans.values():
        req.validate()


def run(cfg):
    api = client(cfg)
    for key, req in selected(cfg).items():
        print("query", key, flush=True)
        if isinstance(req, models.GetMetricDataRequest):
            data = api.get_metric_data(req).body.metric_data
            require(data is not None, "Missing metric data")
            for item in data.results or []:
                print(item.metric_name, item.unit, len(item.series or []), "series")
                for series in item.series or []:
                    print(
                        series.dimensions,
                        [(p.timestamp, p.value) for p in series.points or []],
                    )
        else:
            data = api.get_resource_usage(req).body.resource_usage
            require(data is not None, "Missing usage data")
            print(len(data.groups or []), "groups")
            for group in data.groups or []:
                print(group.dimensions)
                for item in group.items or []:
                    print(
                        item.usage_name,
                        item.unit,
                        item.total,
                        "hours",
                        item.total / 3600 if item.total is not None else "no data",
                    )
                    for bucket in item.buckets or []:
                        print(bucket.start_time, bucket.end_time, bucket.quantity)


if __name__ == "__main__":
    main(run, validate, check)
