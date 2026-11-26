CREATE TABLE IF NOT EXISTS events (
    event_id uuid PRIMARY KEY,
    sensor text NOT NULL,
    event_time timestamptz NOT NULL,
    received_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    pulses integer NOT NULL CHECK (pulses BETWEEN 0 AND 100000),
    late boolean NOT NULL
);

CREATE INDEX IF NOT EXISTS events_day_idx ON events (event_time, sensor);

CREATE TABLE IF NOT EXISTS sensor_clock (
    sensor text PRIMARY KEY,
    max_event_time timestamptz NOT NULL
);

CREATE TABLE IF NOT EXISTS minute_stream (
    minute timestamptz NOT NULL,
    sensor text NOT NULL,
    event_count bigint NOT NULL,
    pulses bigint NOT NULL,
    PRIMARY KEY (minute, sensor)
);

CREATE TABLE IF NOT EXISTS dirty_days (
    day date PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS daily_report (
    day date NOT NULL,
    sensor text NOT NULL,
    event_count bigint NOT NULL,
    pulses bigint NOT NULL,
    late_events bigint NOT NULL,
    PRIMARY KEY (day, sensor)
);
