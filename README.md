# Surge

A flash-sale store that investigates its own outages.

The plan: fake customers rush a sale, something breaks, and two AI agents deal with it. One answers the customers' support tickets. The other reads the metrics and logs, names a likely cause and proposes a fix for a person to approve.

**Status:** just started. So far there is a small store API with health checks and Prometheus metrics. The shop and the agents don't exist yet.

## Run it

You need [uv](https://docs.astral.sh/uv/) and `make`.

```bash
make run    # http://localhost:8080/docs
make test
make lint
```

| Endpoint | What it tells you |
| :-- | :-- |
| `/health` | The API process is up |
| `/ready` | The API can reach PostgreSQL. Returns 503 if it can't |
| `/metrics` | Request counts and timings for Prometheus |

PostgreSQL isn't included yet. Until you set `DATABASE_URL`, for example `postgresql+psycopg://user:password@localhost:5432/surge`, `/ready` returns 503.

## Next

1. PostgreSQL, Kafka, RabbitMQ and Redis in Docker Compose
2. Monitoring with Prometheus, Grafana and Loki
3. Load tests and the first failure report
