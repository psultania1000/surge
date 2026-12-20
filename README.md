# Surge

A flash-sale store that investigates its own outages.

The plan: fake customers rush a sale, something breaks, and two AI agents deal with it. One answers the customers' support tickets. The other reads the metrics and logs, names a likely cause and proposes a fix for a person to approve.

**Status:** early. The databases, queues and a small store API run together. The API only uses PostgreSQL so far. The shop and the agents don't exist yet.

## Run it

You need Docker with about 4 GB of memory available, and `make`.

```bash
make up      # creates .env with random passwords, then starts everything
make memory  # memory used by each container
make down    # stop, keeping the data
```

| What | Where |
| :-- | :-- |
| Store API docs | http://localhost:8080/docs |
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

Each container has a memory limit, because the target is a machine with 8 GB. Everything runs as a single copy, so this setup can't show failover to another machine.

## Next

1. Monitoring with Prometheus, Grafana and Loki
2. Load tests and the first failure report
