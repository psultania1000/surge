# Surge

A flash-sale store that investigates its own outages.

The plan: fake customers rush a sale, something breaks, and two AI agents deal with it. One answers the customers' support tickets. The other reads the metrics and logs, names a likely cause and proposes a fix for a person to approve.

**Status:** early. The databases, queues, monitoring and a small store API run together. The API only uses PostgreSQL so far. The shop and the agents don't exist yet.

## Run it

You need Docker with about 5 GB of memory available, and `make`.

```bash
make up      # creates .env with random passwords, then starts everything
make smoke   # 30-second load check with k6
make memory  # memory used by each container
make down    # stop, keeping the data
```

| What | Where |
| :-- | :-- |
| Store API docs | http://localhost:8080/docs |
| Grafana | http://localhost:3001 (user `admin`, password in `.env`) |
| Prometheus | http://localhost:9090 |
| Alertmanager | http://localhost:9093 |
| RabbitMQ | http://localhost:15672 (user `surge`, password in `.env`) |
| PostgreSQL | `localhost:55432` (user and database `surge`, password in `.env`) |

To work on the API you also need [uv](https://docs.astral.sh/uv/). Then run `make test` and `make lint`.

## What each part is for

| Service | Job |
| :-- | :-- |
| **PostgreSQL** | Will own stock and orders. Includes pgvector for searching help articles later |
| **PgBouncer** | Lets many API connections share 25 database connections |
| **Kafka** | Will carry order events, which several services need to read and replay |
| **RabbitMQ** | Will carry AI agent jobs, which need their own acknowledgement and retries |
| **Redis** | Cache for data that can be lost |
| **Prometheus** | Collects metrics every 10 seconds and checks the alert rules |
| **Alertmanager** | Receives alerts. The incident agent will read them later |
| **Loki and Alloy** | Alloy collects every container's logs and Loki stores them for 7 days |
| **Grafana** | The *Surge overview* dashboard: traffic, response times, errors, which services are up, and logs |

## Monitoring

The store API reports requests by route, such as `/products/{id}`, not by full address. That keeps the number of metrics small however many products there are.

There are two alerts so far: a service Prometheus can't reach for a minute, and more than 1% of API requests failing for two minutes.

Alloy needs the Docker socket to read logs, which effectively gives it full control of Docker. For that reason it publishes no port.

## Limits

- Each container has a memory limit, because the target is a machine with 8 GB.
- Everything runs as a single copy, so this setup can't show failover to another machine.
- Traffic between containers isn't encrypted. Keep it on a trusted network.

## Reports

Each report covers one problem: what broke, why, the fix, and the numbers before and after.

- [001: A database outage made requests hang](docs/reports/001-database-outage-hangs-requests.md)

## Plan

| Phase | Adds |
| :-- | :-- |
| **0. Foundation** | Infrastructure, monitoring, CI, first report. **Done** |
| 1. Store | Catalog, checkout, orders through Kafka, fake payments, web UI |
| 2. Monitoring | Full dashboards, alerts and log search |
| 3. Stress test | 100,000 fake users in 30 minutes, with a report for each problem found |
| 4. Support agent | Tickets, RabbitMQ jobs, tools, approved refunds |
| 5. Incident agent | Alert investigation and approved fixes |
| 6. Launch | Public demo |

More: [architecture and design decisions](docs/architecture.md), [setting up the spare machine](docs/spare-machine-setup.md)
