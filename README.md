# rattle-cron

Match batches of numeric cron schedules against explicit Python datetimes.
This is useful for replaying a job calendar or checking a proposed schedule.

```python
from datetime import datetime
from rattle_cron import cron_matches

monday = datetime(2024, 1, 1, 9, 15)
assert cron_matches(
    [
        ("*/15 9-17 * * 1-5", monday),
        ("0 9 * * *", monday),
    ]
) == [True, False]
```

Five fields separated by single spaces represent minute, hour, day of month,
month and weekday. Sunday is 0 and Saturday is 6. Each field accepts a wildcard,
a wildcard step, or comma-separated numeric values and ascending inclusive ranges
with optional range steps. Numbers have one or two ASCII digits and steps must be
positive. A wildcard step starts at the field minimum, so `*/2` in the month
field matches January, March and subsequent odd months.

The semantics follow the tested subset of pycron 3.3.0. If both day fields
lack a wildcard, either can match. Otherwise both must match. Seconds and
microseconds are ignored. Datetimes use their supplied wall-clock fields with
no conversion or daylight-saving adjustment. Resolve ambiguous or missing wall
times before calling. The function only returns flags and never starts jobs.

One request accepts 500,000 pairs and 65,536 distinct schedules at most,
subject to a 16 MiB total encoded limit. Each schedule must fit 128 ASCII
characters. An invalid schedule rejects the entire batch.
The checked helper covers the choice between the two day rules. The parser,
field masks and Python interface are checked by tests.

The reference uses `pycron.is_now` once per pair. The batch worker parses each
distinct expression once per call. The benchmark includes this reuse across
eight rules and 50,000 pairs in the large case, with eight pairs in the small case.

## Install

Use Python 3.10 or newer on Linux x86-64 with AVX2. For a source build, install the [pinned rattleup toolchain](https://github.com/mikamika06/rattleup/releases/tag/rattle-3237c1496) and put its `bin` directory on PATH. The expected SHA-256 of `rattle-x86_64-linux.tar.zst` is `71fce15c5c67b74e81a5236d9e5d1a3018adb6ad7244cd82bafa6cd810b3d78f`. Use the compiler and standard library from this same unofficial distribution.

From this directory in a virtual environment, run

```sh
python -m pip install .
```

The wheel contains a dedicated worker and its notices. It requires neither the compiler nor any other Python package at runtime. Use batches of trusted local data. Each call that reaches the worker starts a fresh process. Small inputs can be faster in Python.

## Test

The test extra installs reference implementations. Use CPython 3.12 for these tests. Some reference libraries require a newer version than the runtime minimum.

```sh
python -m pip install '.[test]'
python -I -m pytest --import-mode=importlib -q test_api.py
```

The compiler checks 4 local postconditions in `main.rt`. The contracts apply to the annotated helpers. Tests cover the surrounding algorithm, Python conversion and worker protocol. The build runs `rattle-run --proved --release`. A successful build does not establish end-to-end correctness.

Run `python -I bench.py` after installing the test dependencies to compare the reference and installed worker on both bundled inputs. Each timed call includes the Python adapter and process startup.

This standalone distribution uses the binary protocol of [rattle-seqmetrics](https://github.com/daeyoungryu/rattle-seqmetrics/tree/d42950976fb83b676985e085d0d16c4b4dd2bd37). It has its own source, distribution name and executable. The project source is MIT licensed. Bundled runtime components retain their own notices.

## Runtime attribution

Rattle  
Copyright 2026 Anthropic PBC

This product includes software developed at Anthropic PBC.
