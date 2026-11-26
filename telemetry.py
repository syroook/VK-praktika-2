import argparse
import json
import os
import re
import time
from datetime import UTC, date, datetime, time as time_of_day, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen
from uuid import UUID, uuid4

WATERMARK_DELAY = timedelta(minutes=2)
LOCK_KEY = 260202
DEMO_DAY = date(2025, 11, 15)


class EventConflict(Exception):
    pass


def connect():
    import psycopg
    from psycopg.rows import dict_row

    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)


def initialize():
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with connect() as conn:
        for statement in schema.split(";"):
            if statement.strip():
                conn.execute(statement)


def parse_event(data):
    if not isinstance(data, dict):
        raise ValueError("Ожидается JSON-объект")
    try:
        event_id = UUID(data["event_id"])
        sensor = data["sensor"]
        timestamp = datetime.fromisoformat(data["event_time"])
        pulses = data["pulses"]
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise ValueError("Нужны event_id (UUID), sensor, event_time и pulses") from error
    if not isinstance(sensor, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", sensor):
        raise ValueError("Некорректный sensor")
    if timestamp.utcoffset() is None:
        raise ValueError("Укажи часовой пояс event_time")
    if type(pulses) is not int or not 0 <= pulses <= 100_000:
        raise ValueError("pulses должно быть целым числом от 0 до 100000")
    timestamp = timestamp.astimezone(UTC)
    if timestamp > datetime.now(UTC) + timedelta(minutes=5):
        raise ValueError("event_time слишком далеко в будущем")
    return event_id, sensor, timestamp, pulses


def watermark(max_event_time):
    return max_event_time - WATERMARK_DELAY if max_event_time is not None else None


def ingest(event):
    event_id, sensor, timestamp, pulses = event
    with connect() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK_KEY,))
        existing = conn.execute(
            "SELECT sensor, event_time, pulses, late FROM events WHERE event_id = %s", (event_id,)
        ).fetchone()
        if existing:
            if (existing["sensor"], existing["event_time"], existing["pulses"]) != (sensor, timestamp, pulses):
                raise EventConflict("Для этого event_id уже сохранено другое содержимое")
            return {"status": "duplicate", "late": existing["late"]}

        clock = conn.execute(
            "SELECT max_event_time FROM sensor_clock WHERE sensor = %s", (sensor,)
        ).fetchone()
        previous = clock["max_event_time"] if clock else None
        bound = watermark(previous)
        late = bound is not None and timestamp < bound

        conn.execute(
            "INSERT INTO events (event_id, sensor, event_time, pulses, late) VALUES (%s, %s, %s, %s, %s)",
            (event_id, sensor, timestamp, pulses, late),
        )
        conn.execute(
            "INSERT INTO sensor_clock (sensor, max_event_time) VALUES (%s, %s) "
            "ON CONFLICT (sensor) DO UPDATE SET max_event_time = "
            "GREATEST(sensor_clock.max_event_time, EXCLUDED.max_event_time)",
            (sensor, timestamp),
        )
        conn.execute(
            "INSERT INTO dirty_days (day) VALUES (%s) ON CONFLICT DO NOTHING", (timestamp.date(),)
        )
        if not late:
            minute = timestamp.replace(second=0, microsecond=0)
            conn.execute(
                "INSERT INTO minute_stream (minute, sensor, event_count, pulses) VALUES (%s, %s, 1, %s) "
                "ON CONFLICT (minute, sensor) DO UPDATE SET "
                "event_count = minute_stream.event_count + 1, pulses = minute_stream.pulses + EXCLUDED.pulses",
                (minute, sensor, pulses),
            )
    return {"status": "accepted", "late": late, "watermark": watermark(max(timestamp, previous or timestamp))}


def day_bounds(day):
    start = datetime.combine(day, time_of_day.min, tzinfo=UTC)
    return start, start + timedelta(days=1)


def build_daily(conn, day):
    start, end = day_bounds(day)
    conn.execute(
        "INSERT INTO daily_report (day, sensor, event_count, pulses, late_events) "
        "SELECT %s, sensor, count(*), sum(pulses), count(*) FILTER (WHERE late) "
        "FROM events WHERE event_time >= %s AND event_time < %s GROUP BY sensor "
        "ON CONFLICT (day, sensor) DO UPDATE SET event_count = EXCLUDED.event_count, "
        "pulses = EXCLUDED.pulses, late_events = EXCLUDED.late_events",
        (day, start, end),
    )
    conn.execute("DELETE FROM dirty_days WHERE day = %s", (day,))


def refresh_day(day):
    with connect() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK_KEY,))
        build_daily(conn, day)


def refresh_closed_days():
    with connect() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK_KEY,))
        ready = conn.execute(
            "SELECT day FROM dirty_days WHERE day < %s ORDER BY day LIMIT 30", (datetime.now(UTC).date(),)
        ).fetchall()
        for row in ready:
            build_daily(conn, row["day"])
    return [row["day"] for row in ready]


def read_stream(sensor):
    with connect() as conn:
        return conn.execute(
            "SELECT minute, sensor, event_count, pulses FROM minute_stream "
            "WHERE sensor = %s ORDER BY minute DESC LIMIT 60", (sensor,)
        ).fetchall()


def read_daily(day, sensor):
    with connect() as conn:
        return conn.execute(
            "SELECT day, sensor, event_count, pulses, late_events FROM daily_report "
            "WHERE day = %s AND sensor = %s", (day, sensor)
        ).fetchone()


def encode(value):
    return json.dumps(value, ensure_ascii=False, default=str).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, value):
        payload = encode(value)
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_POST(self):
        if self.path != "/events":
            self.respond(404, {"error": "Маршрут не найден"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 8192:
                raise ValueError("Пустой или слишком большой запрос")
            event = parse_event(json.loads(self.rfile.read(length)))
            result = ingest(event)
        except ValueError as error:
            self.respond(400, {"error": str(error)})
            return
        except EventConflict as error:
            self.respond(409, {"error": str(error)})
            return
        except Exception as error:
            print(error, flush=True)
            self.respond(503, {"error": "Попробуй снова с тем же event_id"})
            return
        self.respond(201 if result["status"] == "accepted" else 200, result)

    def do_GET(self):
        url = urlsplit(self.path)
        params = parse_qs(url.query)
        try:
            if url.path == "/health":
                with connect() as conn:
                    conn.execute("SELECT count(*) FROM events")
                result = {"status": "ok"}
            elif url.path == "/stream":
                result = read_stream(params["sensor"][0])
            elif url.path == "/daily":
                day = date.fromisoformat(params["day"][0])
                result = read_daily(day, params["sensor"][0])
            else:
                self.respond(404, {"error": "Маршрут не найден"})
                return
        except (KeyError, ValueError):
            self.respond(400, {"error": "Укажи sensor, для /daily также day в формате YYYY-MM-DD"})
            return
        except Exception as error:
            print(error, flush=True)
            self.respond(503, {"error": "База данных недоступна"})
            return
        self.respond(200, result)


def http(path, data=None):
    body = encode(data) if data is not None else None
    request = Request(
        "http://127.0.0.1:8080" + path, data=body,
        headers={"Content-Type": "application/json"} if body is not None else {},
    )
    try:
        with urlopen(request, timeout=10) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        return error.code, json.load(error)


def verify_demo():
    sensor = f"meter-{uuid4().hex[:12]}"
    next_day = DEMO_DAY + timedelta(days=1)

    def event(clock, pulses, day=DEMO_DAY):
        return {
            "event_id": str(uuid4()), "sensor": sensor,
            "event_time": f"{day}T{clock}Z", "pulses": pulses,
        }

    events = [event("12:02:10", 3), event("12:00:50", 5), event("12:04:40", 6)]
    outcomes = [http("/events", item) for item in events]
    assert all(code == 201 and not item["late"] for code, item in outcomes), outcomes

    duplicate = http("/events", events[0])
    conflict = http("/events", {**events[0], "pulses": 4})
    assert duplicate[0] == 200 and duplicate[1]["status"] == "duplicate", duplicate
    assert conflict[0] == 409, conflict

    daily_url = "/daily?" + urlencode({"day": DEMO_DAY, "sensor": sensor})
    refresh_day(DEMO_DAY)
    before_status, before = http(daily_url)
    assert before_status == 200 and before["event_count"] == 3 and before["pulses"] == 14, before

    delayed = event("12:01:05", 7)
    delayed_result = http("/events", delayed)
    delayed_retry = http("/events", delayed)
    assert delayed_result[0] == 201 and delayed_result[1]["late"], delayed_result
    assert delayed_retry[0] == 200 and delayed_retry[1]["late"], delayed_retry
    assert http("/events", event("00:00:00", 9, next_day))[0] == 201

    refresh_day(DEMO_DAY)
    final_status, final = http(daily_url)
    assert final_status == 200 and (final["event_count"], final["pulses"], final["late_events"]) == (4, 21, 1), final
    refresh_day(DEMO_DAY)
    assert http(daily_url)[1] == final

    refresh_day(next_day)
    _, tomorrow = http("/daily?" + urlencode({"day": next_day, "sensor": sensor}))
    assert tomorrow["event_count"] == 1 and tomorrow["pulses"] == 9, tomorrow

    stream_status, windows = http("/stream?" + urlencode({"sensor": sensor}))
    assert stream_status == 200 and sum(row["event_count"] for row in windows) == 4, windows
    assert not any("12:01:00" in row["minute"] for row in windows), windows
    with connect() as conn:
        raw = conn.execute(
            "SELECT count(*) AS count, count(*) FILTER (WHERE late) AS late FROM events WHERE sensor = %s",
            (sensor,),
        ).fetchone()
    assert raw == {"count": 5, "late": 1}, raw

    print(encode({
        "result": "passed",
        "sensor": sensor,
        "posts": outcomes,
        "duplicate": duplicate,
        "conflicting_id": conflict,
        "late_event": delayed_result,
        "late_retry": delayed_retry,
        "minute_windows": windows,
        "raw": raw,
        "daily_before_late_event": before,
        "daily_after_late_event": final,
        "daily_next_day": tomorrow,
        "second_rebuild_equal": True,
    }).decode())


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("serve")
    commands.add_parser("batch-loop")
    commands.add_parser("demo")
    run = commands.add_parser("batch")
    run.add_argument("day", type=date.fromisoformat)
    args = parser.parse_args()

    if args.command == "serve":
        initialize()
        with ThreadingHTTPServer(("0.0.0.0", 8080), Handler) as server:
            server.serve_forever()
    elif args.command == "batch-loop":
        while True:
            days = refresh_closed_days()
            if days:
                print(f"Rebuilt UTC days: {', '.join(map(str, days))}", flush=True)
            time.sleep(30)
    elif args.command == "batch":
        refresh_day(args.day)
        print(f"Rebuilt UTC day: {args.day}")
    else:
        verify_demo()


if __name__ == "__main__":
    main()
