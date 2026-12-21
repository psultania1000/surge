# 001: A database outage made requests hang

**Goal.** Check that the API fails quickly and recovers when PostgreSQL stops.

**Setup.** The whole stack on an Apple M2 Mac in Docker Desktop (8 CPUs, 8 GB). The PostgreSQL container was stopped and started again while `/ready` was called one request at a time. There was no other load.

## Problem 1: requests hung

`/ready` didn't answer within 10 seconds, when the test gave up. `/health` still answered in 10 ms.

**Cause.** The API connects through PgBouncer, which stayed up and accepted the connection. It then kept the request waiting for a database connection. Its default `query_wait_timeout` is 120 seconds. The API's own 2-second connection timeout didn't help, because connecting to PgBouncer had worked.

**Fix.** `query_wait_timeout = 3`, `server_connect_timeout = 2` and `server_login_retry = 1`.

## Problem 2: recovery was sometimes slow

After the first fix, the first test showed recovery in 2 seconds. A repeat took 13 seconds. In six more runs, the first took 11.2 seconds and the other five took 0.3.

**Cause.** When a container stops, Docker removes its name. PgBouncer remembers a failed name lookup for 15 seconds by default, so it kept failing after PostgreSQL was back. The logs show one failed lookup being reused for 12 seconds. The quick runs avoided this because PgBouncer still remembered the old address, which it keeps for up to 15 seconds.

**Fix.** `dns_nxdomain_ttl = 1`. The retest waited 17 seconds before each outage, so that the old address had expired.

## Result

| | Before | After |
| :-- | --: | --: |
| First `/ready` after the outage | over 10 s, no answer | about 3 s, 503 |
| Next requests | not measured | 0.01 s, 503 |
| Ready again after PostgreSQL restarts | up to 13 s | 0.3 s in 3 of 3 runs |

All settings are in `infra/compose.yaml`.

**Trade-off.** The 3-second limit also applies when the database is only busy. Requests that wait longer for a connection will fail, so the stress tests need to watch for this.

**Lesson.** One run wasn't enough. The first measurement missed the second problem completely.

**Still to check.** Repeat this during a sale in phase 3, with many requests at once.
