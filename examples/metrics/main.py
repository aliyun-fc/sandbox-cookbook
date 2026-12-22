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


def validate(cfg):
    need(
        cfg,
        "ALIBABA_CLOUD_ACCESS_KEY_ID",
        "ALIBABA_CLOUD_ACCESS_KEY_SECRET",
        "SANDBOX_TEAM_ID",
    )
    region(cfg)


def check():
    require(
        hasattr(Client, "get_metric_data") and hasattr(Client, "get_resource_usage"),
        "Upgrade native SDK",
    )


def metrics(api, team):
    current = api.get_metric_data(
        models.GetMetricDataRequest(
            metric_names=["cpuUsedCores", "memoryUsedBytes"], period=60, team_id=team
        )
    ).body.metric_data
    require(current is not None, "No metrics response")
    for item in current.results or []:
        values = [p.value for s in item.series or [] for p in s.points or []]
        print(item.metric_name, item.unit, values[-1] if values else "no data")


def run(cfg):
    api = client(cfg)
    team = cfg["SANDBOX_TEAM_ID"]
    if cfg.get("USAGE_ONLY") != "1":
        metrics(api, team)
    else:
        print("Skipping monitoring, querying usage only")
    end = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    usage = api.get_resource_usage(
        models.GetResourceUsageRequest(
            team_id=team,
            usage_names=["activeVCPU", "activeMemory", "totalDisk"],
            granularity="All",
            start_time=(end - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            end_time=end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
    ).body.resource_usage
    require(usage is not None, "No usage response")
    print("groups", len(usage.groups or []))
    for group in usage.groups or []:
        for item in group.items or []:
            print(item.usage_name, item.total, item.unit)


if __name__ == "__main__":
    main(run, validate, check)
