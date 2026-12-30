"""pycron.is_now on 8 or 50,000 (schedule, timestamp) pairs, eight rules."""

from datetime import datetime, timedelta, timezone

from pycron import is_now


def inputs(small: bool):
    rules = (
        "*/5 8-18 * * 1-5",
        "0,15,30,45 * * * *",
        "* * 1,15 * 0",
        "10-50/5 0-23/2 * */2 *",
        "*/3 * */2 * 1-5",
        "* 9-17 * * 1-5",
        "0 0 1 1 *",
        "*/2 */3 * * *",
    )
    start = datetime(2024, 1, 1, tzinfo=timezone.utc)
    return [
        (rules[i % 8], start + timedelta(minutes=17 * (i // 8)))
        for i in range(8 if small else 50_000)
    ]


def reference(data):
    return [is_now(rule, stamp) for rule, stamp in data]


if __name__ == "__main__":
    from statistics import median
    from time import perf_counter_ns

    import pytest
    from rattle_cron import cron_matches

    for small in (True, False):
        data = inputs(small)
        expected = reference(data)
        funcs = [reference, cron_matches] + [
            globals()[key] for key in ["other", "baseline"] if key in globals()
        ]
        times = {f.__name__: [] for f in funcs}
        for i in range(13):
            for f in funcs if i % 2 else reversed(funcs):
                t = perf_counter_ns()
                answer = f(data)
                ms = (perf_counter_ns() - t) / 1e6
                if answer != expected:
                    assert answer == pytest.approx(expected, abs=1e-12, rel=1e-12)
                if i:
                    times[f.__name__].append(ms)
        print(
            "small" if small else "large",
            "median ms",
            {key: median(vals) for key, vals in times.items()},
        )
