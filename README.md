# Monitoring & Alerting Stack: Prometheus, Grafana, Alertmanager, Loki

A complete observability stack that runs with a single command. It monitors an instrumented demo web service and the host it runs on, visualises the data in Grafana, sends alerts to Slack, and centralises container logs with Loki.

> Deploying is only half the job. This project covers what happens **after** deployment: knowing when something is slow, failing, or down, and being able to find out why.

## Architecture

```
                    ┌────────────┐   scrape    ┌──────────────┐
  loadgen ─────────▶│  demo-app  │◀────────────│              │
  (traffic)         │ /metrics   │             │              │      ┌──────────────┐
                    └─────┬──────┘             │  Prometheus  │─────▶│ Alertmanager │──▶ Slack / Email
                          │ stdout logs        │              │alerts└──────────────┘
   node-exporter ─────────┼───────scrape──────▶│              │
   cAdvisor ──────────────┼───────scrape──────▶└──────┬───────┘
                          ▼                           │ PromQL
                    ┌───────────┐   push   ┌────────┐ │      ┌─────────┐
                    │ Promtail  │─────────▶│  Loki  │─┴─────▶│ Grafana │
                    └───────────┘          └────────┘  LogQL └─────────┘
```

| Component | Role |
|---|---|
| **demo-app** | Flask service exposing request count and latency histograms at `/metrics` |
| **loadgen** | Generates steady mixed traffic (fast, slow and failing requests) |
| **Prometheus** | Scrapes metrics every 15s, evaluates alert rules |
| **node-exporter** | Host CPU, memory, disk metrics |
| **cAdvisor** | Per-container CPU and memory |
| **Alertmanager** | Groups, deduplicates and routes alerts to Slack |
| **Loki + Promtail** | Collects every container's logs and makes them queryable |
| **Grafana** | Dashboards and log explorer, fully provisioned as code |

## Quick start

Requirements: Docker and Docker Compose v2.

```bash
git clone https://github.com/<your-username>/monitoring-stack.git
cd monitoring-stack
cp .env.example .env        # optional: add your Slack webhook
docker compose up -d --build
```

| Service | URL | Login |
|---|---|---|
| Grafana | http://localhost:3000 | admin / admin |
| Prometheus | http://localhost:9090 | |
| Alertmanager | http://localhost:9093 | |
| Demo app | http://localhost:5000 | |

Open Grafana, then **Dashboards → Monitoring → Monitoring Overview**. Data appears within about a minute.

## Dashboard

The provisioned **Monitoring Overview** dashboard shows:

- Status tiles: app up/down, targets up, host CPU %, memory %, p95 latency, 5xx error rate
- Host CPU and memory over time
- Per-container CPU and memory (cAdvisor)
- Request rate by endpoint
- Request latency percentiles (p50 / p95 / p99)
- Error rate (5xx %)
- Live application logs from Loki

![Dashboard](docs/dashboard.png)

## Alert rules

Defined in [`prometheus/alert.rules.yml`](prometheus/alert.rules.yml):

| Alert | Condition | For | Severity |
|---|---|---|---|
| `ServiceDown` | `up == 0` | 1m | critical |
| `HighCPUUsage` | host CPU > 80% | 2m | warning |
| `HighMemoryUsage` | host memory > 85% | 5m | warning |
| `HighRequestLatency` | p95 latency > 1s | 2m | warning |
| `HighErrorRate` | 5xx responses > 10% | 2m | critical |

### Connecting Slack

1. Create an [incoming webhook](https://api.slack.com/messaging/webhooks) for your channel.
2. Put it in `.env` (this file is git-ignored, so the secret is never committed):
   ```
   SLACK_WEBHOOK_URL=https://hooks.slack.com/services/XXX/YYY/ZZZ
   SLACK_CHANNEL=#alerts
   ```
3. `docker compose up -d alertmanager`

Prefer email? A ready-to-edit SMTP receiver is included, commented out, in `alertmanager/alertmanager.yml.tmpl`.

## See the alerts fire

```bash
./scripts/trigger-alerts.sh down      # stop the app        -> ServiceDown
./scripts/trigger-alerts.sh errors    # burst of 500s       -> HighErrorRate
./scripts/trigger-alerts.sh latency   # slow requests       -> HighRequestLatency
./scripts/trigger-alerts.sh cpu        # burn CPU            -> HighCPUUsage
```

Watch them move from *Pending* to *Firing* at http://localhost:9090/alerts, then arrive in Slack.

## Exploring logs

In Grafana go to **Explore → Loki** and try:

```logql
{service="demo-app"}                          # all app logs
{service="demo-app"} |= "ERROR"               # only errors
sum(rate({service="demo-app"} |= "ERROR"[1m]))  # error log rate
```

## Useful PromQL

```promql
# p95 latency
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))

# error ratio
sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))
```

## Project structure

```
.
├── docker-compose.yml
├── app/                  # instrumented Flask demo service
├── loadgen/              # traffic generator
├── prometheus/           # scrape config + alert rules
├── alertmanager/         # routing config template + entrypoint
├── loki/  promtail/      # log storage and shipping
├── grafana/              # provisioned datasources + dashboard JSON
└── scripts/              # alert trigger helpers
```

## Notes and next steps

- On Docker Desktop (Mac/Windows) node-exporter and cAdvisor report on the Docker VM rather than the physical machine.
- Ideas to extend: deploy the same stack on Kubernetes with `kube-prometheus-stack`, add Blackbox Exporter for uptime probes, add Loki alert rules, and add Terraform to provision it on AWS EC2.

## Tech

Prometheus · Grafana · Alertmanager · Loki · Promtail · node-exporter · cAdvisor · Docker Compose · Python/Flask · PromQL · LogQL

---
*Implemented a monitoring stack with Prometheus and Grafana, building dashboards and alert rules for latency and resource metrics, with centralized logging via Loki.*
