# Docker evidence

Run at 2026-11-27T01:10:47.9410558+03:00

## docker compose up -d --build --wait --wait-timeout 180

~~~text
#1 [internal] load local bake definitions
#1 reading from stdin 446B 0.1s done
#1 DONE 0.1s

#2 [internal] load build definition from Dockerfile
#2 transferring dockerfile: 241B 0.0s done
#2 DONE 0.1s

#3 [internal] load metadata for docker.io/library/python:3.13-slim
#3 ...

#4 [auth] library/python:pull token for registry-1.docker.io
#4 DONE 0.0s

#3 [internal] load metadata for docker.io/library/python:3.13-slim
#3 DONE 1.6s

#5 [internal] load .dockerignore
#5 transferring context: 98B 0.0s done
#5 DONE 0.1s

#6 [internal] load build context
#6 transferring context: 13.76kB 0.0s done
#6 DONE 0.1s

#7 [1/5] FROM docker.io/library/python:3.13-slim@sha256:7249d5587b78209a006dc4a3b5340678f84ea729239193aa559962cd8c1fce50
#7 resolve docker.io/library/python:3.13-slim@sha256:7249d5587b78209a006dc4a3b5340678f84ea729239193aa559962cd8c1fce50 0.1s done
#7 DONE 0.1s

#8 [2/5] WORKDIR /app
#8 CACHED

#9 [3/5] COPY requirements.txt .
#9 DONE 0.1s

#10 [4/5] RUN pip install --no-cache-dir -r requirements.txt
#10 3.247 Collecting psycopg==3.2.12 (from psycopg[binary]==3.2.12->-r requirements.txt (line 1))
#10 3.709   Downloading psycopg-3.2.12-py3-none-any.whl.metadata (4.5 kB)
#10 4.107 Collecting psycopg-binary==3.2.12 (from psycopg[binary]==3.2.12->-r requirements.txt (line 1))
#10 4.140   Downloading psycopg_binary-3.2.12-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl.metadata (2.9 kB)
#10 4.175 Downloading psycopg-3.2.12-py3-none-any.whl (206 kB)
#10 4.282 Downloading psycopg_binary-3.2.12-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl (4.4 MB)
#10 4.717    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 4.4/4.4 MB 10.3 MB/s  0:00:00
#10 4.843 Installing collected packages: psycopg-binary, psycopg
#10 5.152 
#10 5.154 Successfully installed psycopg-3.2.12 psycopg-binary-3.2.12
#10 5.154 WARNING: Running pip as the 'root' user can result in broken permissions and conflicting behaviour with the system package manager, possibly rendering your system unusable. It is recommended to use a virtual environment instead: https://pip.pypa.io/warnings/venv. Use the --root-user-action option if you know what you are doing and want to suppress this warning.
#10 5.156 
#10 5.156 [notice] A new release of pip is available: 26.2.2 -> 26.3
#10 5.156 [notice] To update, run: pip install --upgrade pip
#10 DONE 5.4s

#11 [5/5] COPY telemetry.py schema.sql ./
#11 DONE 0.1s

#12 exporting to image
#12 exporting layers
#12 exporting layers 1.1s done
#12 exporting manifest sha256:d242a56b8e868cad59522d7726f9a2b5f56bc5b0df723919573bcfdc63437f51 0.0s done
#12 exporting config sha256:bab0ced3c2267a2930e7bcf085c534efac66f145e54815462884cd5a2ed75092 0.0s done
#12 exporting attestation manifest sha256:940dea1d28af8e67c9db0956a54ceb0059c99fec731d61fc40c38f44cadcc4d8 0.0s done
#12 exporting manifest list sha256:9d4daf38cdd50690e00ecd5a52956f2fd115222566eb04b0eeddd029430de92e
#12 exporting manifest list sha256:9d4daf38cdd50690e00ecd5a52956f2fd115222566eb04b0eeddd029430de92e 0.0s done
#12 naming to docker.io/library/p2-stream-v2:local done
#12 unpacking to docker.io/library/p2-stream-v2:local
#12 unpacking to docker.io/library/p2-stream-v2:local 0.4s done
#12 DONE 1.7s

#13 resolving provenance for metadata file
#13 DONE 0.0s
 api  Built
 Network p2-stream-v2_default  Creating
 Network p2-stream-v2_default  Created
 Volume "p2-stream-v2_stream_data"  Creating
 Volume "p2-stream-v2_stream_data"  Created
 Container p2-stream-v2-db-1  Creating
 Container p2-stream-v2-db-1  Created
 Container p2-stream-v2-api-1  Creating
 Container p2-stream-v2-api-1  Created
 Container p2-stream-v2-batch-1  Creating
 Container p2-stream-v2-batch-1  Created
 Container p2-stream-v2-db-1  Starting
 Container p2-stream-v2-db-1  Started
 Container p2-stream-v2-db-1  Waiting
 Container p2-stream-v2-db-1  Healthy
 Container p2-stream-v2-api-1  Starting
 Container p2-stream-v2-api-1  Started
 Container p2-stream-v2-api-1  Waiting
 Container p2-stream-v2-api-1  Healthy
 Container p2-stream-v2-batch-1  Starting
 Container p2-stream-v2-batch-1  Started
 Container p2-stream-v2-db-1  Waiting
 Container p2-stream-v2-api-1  Waiting
 Container p2-stream-v2-batch-1  Waiting
 Container p2-stream-v2-batch-1  Healthy
 Container p2-stream-v2-api-1  Healthy
 Container p2-stream-v2-db-1  Healthy
~~~

Exit code: 0

## docker compose ps -a

~~~text
NAME                   IMAGE                     COMMAND                  SERVICE   CREATED         STATUS                   PORTS
p2-stream-v2-api-1     p2-stream-v2:local        "python telemetry.py…"   api       9 seconds ago   Up 4 seconds (healthy)   127.0.0.1:53627->8080/tcp
p2-stream-v2-batch-1   p2-stream-v2:local        "python telemetry.py…"   batch     9 seconds ago   Up 1 second              8080/tcp
p2-stream-v2-db-1      postgres:17.12-bookworm   "docker-entrypoint.s…"   db        9 seconds ago   Up 8 seconds (healthy)   5432/tcp
~~~

Exit code: 0

## docker ps --filter label=com.docker.compose.project=p2-stream-v2

~~~text
CONTAINER ID   IMAGE                     COMMAND                  CREATED         STATUS                   PORTS                       NAMES
23b321eac1f7   p2-stream-v2:local        "python telemetry.py…"   9 seconds ago   Up 1 second              8080/tcp                    p2-stream-v2-batch-1
407cc59d6fc2   p2-stream-v2:local        "python telemetry.py…"   9 seconds ago   Up 4 seconds (healthy)   127.0.0.1:53627->8080/tcp   p2-stream-v2-api-1
5479bb835b7a   postgres:17.12-bookworm   "docker-entrypoint.s…"   9 seconds ago   Up 8 seconds (healthy)   5432/tcp                    p2-stream-v2-db-1
~~~

Exit code: 0

## docker compose port api 8080

~~~text
127.0.0.1:53627
~~~

Exit code: 0

## docker compose exec -T api python telemetry.py demo

~~~text
{"result": "passed", "sensor": "meter-5d7c063a0ade", "posts": [[201, {"status": "accepted", "late": false, "watermark": "2025-11-15 12:00:10+00:00"}], [201, {"status": "accepted", "late": false, "watermark": "2025-11-15 12:00:10+00:00"}], [201, {"status": "accepted", "late": false, "watermark": "2025-11-15 12:02:40+00:00"}]], "duplicate": [200, {"status": "duplicate", "late": false}], "conflicting_id": [409, {"error": "Для этого event_id уже сохранено другое содержимое"}], "late_event": [201, {"status": "accepted", "late": true, "watermark": "2025-11-15 12:02:40+00:00"}], "late_retry": [200, {"status": "duplicate", "late": true}], "minute_windows": [{"minute": "2025-11-16 00:00:00+00:00", "sensor": "meter-5d7c063a0ade", "event_count": 1, "pulses": 9}, {"minute": "2025-11-15 12:04:00+00:00", "sensor": "meter-5d7c063a0ade", "event_count": 1, "pulses": 6}, {"minute": "2025-11-15 12:02:00+00:00", "sensor": "meter-5d7c063a0ade", "event_count": 1, "pulses": 3}, {"minute": "2025-11-15 12:00:00+00:00", "sensor": "meter-5d7c063a0ade", "event_count": 1, "pulses": 5}], "raw": {"count": 5, "late": 1}, "daily_before_late_event": {"day": "2025-11-15", "sensor": "meter-5d7c063a0ade", "event_count": 3, "pulses": 14, "late_events": 0}, "daily_after_late_event": {"day": "2025-11-15", "sensor": "meter-5d7c063a0ade", "event_count": 4, "pulses": 21, "late_events": 1}, "daily_next_day": {"day": "2025-11-16", "sensor": "meter-5d7c063a0ade", "event_count": 1, "pulses": 9, "late_events": 0}, "second_rebuild_equal": true}
~~~

Exit code: 0

Result: Compose and streaming/batch scenario passed.
