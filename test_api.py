import random
from datetime import datetime, timedelta, timezone
from itertools import product

import pycron
import pytest
from rattle_cron import cron_matches


def test_examples():
    t = datetime(2024, 1, 1, 9, 15)
    assert cron_matches([]) == []
    assert cron_matches(iter([("*/15 9-17 * * 1-5", t), ("0 9 * * *", t)])) == [
        True,
        False,
    ]


def test_day_rule():
    t = datetime(2024, 1, 1)
    pairs = [
        (f"* * {a} * {b}", t)
        for a, b in product(("1", "2", "*", "*/2"), ("1", "2", "*", "*/2"))
    ]
    assert cron_matches(pairs) == [pycron.is_now(*pair) for pair in pairs]


def test_steps_and_leap_day():
    t = datetime(2024, 2, 29)
    pairs = [
        ("* * */2 * *", t),
        ("* * * */2 *", t),
        ("* * 29 2 *", t),
        ("0 0 * * 0", datetime(2024, 3, 3)),
        ("59 23 31 12 *", datetime.max),
        ("* * * * *", datetime.min),
    ]
    assert cron_matches(pairs) == [True, False, True, True, True, True]


def test_wall_clock_and_fold():
    t = datetime(2024, 10, 27, 2, 35, 59, 999, tzinfo=timezone(timedelta(hours=2)))
    pairs = [
        ("35 2 * * 0", x) for x in (t, t.replace(fold=1), t.astimezone(timezone.utc))
    ]
    assert cron_matches(pairs) == [True, True, False]


def test_generated_schedule_pairs():
    rng = random.Random(1301)
    fields = (
        ("*/15", "0", "15-45/10", "03,07,45", "*"),
        ("*/4", "9-21/2", "0,12,23", "*"),
        ("1,15", "*/2", "1-28/5", "*"),
        ("1-6", "2,12", "*/3", "*"),
        ("0", "1-5", "0,6", "*/2", "*"),
    )
    start = datetime(2023, 1, 1)
    pairs = [
        (
            " ".join((rng.choice(f) for f in fields)),
            start + timedelta(minutes=rng.randrange(1100000)),
        )
        for _ in range(4096)
    ]
    result = cron_matches(pairs)
    assert all((type(x) is bool for x in result))
    assert result == [pycron.is_now(*pair) for pair in pairs]


@pytest.mark.parametrize(
    "rule",
    [
        "",
        "* * * *",
        "* * * * * *",
        "*  * * * *",
        "60 * * * *",
        "* 24 * * *",
        "* * 0 * *",
        "* * 32 * *",
        "* * * 0 *",
        "* * * 13 *",
        "* * * * 7",
        "* * * * Sun",
        "*/0 * * * *",
        "00-35/0 * * * *",
        "1/5 * * * *",
        "* * * * 6-1",
        "1,,2 * * * *",
        "*,2 * * * *",
        "*/2/3 * * * *",
        "一 * * * *",
        "000 * * * *",
        "0" * 129,
    ],
)
def test_invalid_expression_rejects_entire_batch(rule):
    with pytest.raises(ValueError):
        cron_matches([("* * * * *", datetime.min), (rule, datetime.max)])


@pytest.mark.parametrize("pair", [(None, datetime.min), ("* * * * *", None)])
def test_type(pair):
    with pytest.raises(TypeError):
        cron_matches([pair])


def test_reject_foreign_operation():
    import struct

    import pytest
    import rattle_cron as local

    with pytest.raises(local.InvalidInput):
        local._send(bytearray(struct.pack("<III", 9999, 0, 0)))
