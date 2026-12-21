# Architecture

Parts marked *planned* don't exist yet.

```mermaid
flowchart LR
  web["Web app (planned)"] --> store[store-api]
  store --> redis[(Redis)]
  store --> pgb[PgBouncer] --> pg[(PostgreSQL)]
  store -. planned .-> kafka[[Kafka]]
  kafka -. planned .-> worker["order-worker (planned)"]
  worker -.-> pay["payments-sim (planned)"]
  support["support-api (planned)"] -.-> rabbit[[RabbitMQ]]
  rabbit -.-> agents["agents (planned)"]
  agents -.-> tools["mcp-tools (planned)"]
  prom[Prometheus] --> am[Alertmanager]
  am -. planned .-> agents
```

## Decisions

**Kafka for order events, RabbitMQ for agent jobs.** Several services need to read and replay order events, which suits a log. An agent job belongs to one worker and needs its own acknowledgement, priority and retry, which suits a queue.

**PostgreSQL owns stock and orders.** Redis only holds data that can be lost, so it runs without saving to disk and drops old keys when full.

**Orders and their events are saved together** *(planned)*. The event is written to an outbox table in the same transaction as the order. Consumers ignore events they have already handled.

**PgBouncer in transaction mode.** Many API connections share 25 database connections. Server-side prepared statements are turned off in the API because a client can get a different connection for each transaction.

**Two health checks.** `/health` says the process is up. `/ready` also checks the database. Docker uses `/health`, so a database outage doesn't mark the API itself as broken.

**Start simple.** Stock will use plain database locking first. Faster designs are added only when a stress test shows the need, so every report has a real "before".

## Memory limits

The target is a machine with 8 GB.

| Container | Limit (MB) |
| :-- | --: |
| PostgreSQL | 1,000 |
| Kafka | 1,000 |
| RabbitMQ | 350 |
| Prometheus | 350 |
| Grafana | 512 |
| Loki | 300 |
| Redis | 250 |
| Alloy | 250 |
| store-api | 250 |
| PgBouncer, Alertmanager | 64 each |
| **Total** | **4,390** |

Measured on the Mac during the smoke test, the containers used about 1,280 MB in total. Kafka (419 MB) and Grafana (347 MB) were the largest. PostgreSQL used only 33 MB because there is no data yet, so expect much more once the store is built.
