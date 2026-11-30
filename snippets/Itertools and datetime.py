# =====================================================================
# itertools — advanced iterator tools
#
# These functions RETURN ITERATORS.
# They are efficient because they DO NOT create full lists in memory.
# =====================================================================

import itertools as it

# ---------------------------------------------------------
# Infinite iterators
# ---------------------------------------------------------
it.count(start=0, step=1)
# → 0, 1, 2, 3, ... forever

it.cycle([1, 2, 3])
# → 1, 2, 3, 1, 2, 3, ... forever

it.repeat(10, 3)
# → 10, 10, 10


# ---------------------------------------------------------
# Accumulation and chaining
# ---------------------------------------------------------
it.accumulate([1, 2, 3])
# running totals: 1, 3, 6

it.chain([1, 2], [3, 4])
# flatten lists: 1, 2, 3, 4


# ---------------------------------------------------------
# Filtering and slicing
# ---------------------------------------------------------
it.islice(range(100), 10, 20)
# slice without making a list:
# → 10, 11, 12, ... 19

it.takewhile(lambda x: x < 5, [1, 2, 3, 6, 7])
# stop when condition becomes False:
# → 1, 2, 3

it.dropwhile(lambda x: x < 5, [1, 2, 3, 6, 7])
# skip values while condition is True, then return the rest:
# → 6, 7


# ---------------------------------------------------------
# Grouping
# ---------------------------------------------------------
it.groupby([1, 1, 2, 2, 3, 3])
# groups consecutive identical items:
# group 1 → [1, 1]
# group 2 → [2, 2]
# group 3 → [3, 3]
# NOTE: input must be pre-sorted for meaningful grouping.


# ===========================================================
# datetime — working with dates and times
# ===========================================================

from datetime import datetime, date, timedelta

# Current date/time
now = datetime.now()
today = date.today()

# Creating a date
d = date(2024, 5, 17)
dt = datetime(2024, 5, 17, 14, 30)

# Formatting dates
dt.strftime("%Y-%m-%d")       # "2024-05-17"
dt.strftime("%H:%M:%S")

# Parsing from string
s = "2024-05-17 14:30"
parsed = datetime.strptime(s, "%Y-%m-%d %H:%M")

# Timedelta (adding/subtracting time)
tomorrow = today + timedelta(days=1)
one_hour_later = now + timedelta(hours=1)

# Differences
delta = datetime(2024,1,1) - datetime(2023,1,1)
delta.days


# =====================================================================
# itertools — combinatorics and more (results shown with list())
# =====================================================================

# ---------------------------------------------------------
# product, permutations, combinations
# ---------------------------------------------------------
import itertools as it

list(it.product("ab", [1, 2]))
# → [('a', 1), ('a', 2), ('b', 1), ('b', 2)]   (nested for-loops)
list(it.product([0, 1], repeat=2))
# → [(0, 0), (0, 1), (1, 0), (1, 1)]

list(it.permutations("abc", 2))
# → [('a', 'b'), ('a', 'c'), ('b', 'a'), ('b', 'c'), ('c', 'a'), ('c', 'b')]   (order matters)
list(it.combinations("abc", 2))
# → [('a', 'b'), ('a', 'c'), ('b', 'c')]   (order does not matter)
list(it.combinations_with_replacement("ab", 2))
# → [('a', 'a'), ('a', 'b'), ('b', 'b')]

len(list(it.combinations(range(10), 3)))   # → 120 (10 choose 3)


# ---------------------------------------------------------
# zip_longest, pairwise, starmap, chain.from_iterable, compress
# ---------------------------------------------------------
import itertools as it

list(it.zip_longest([1, 2, 3], "ab", fillvalue="-"))
# → [(1, 'a'), (2, 'b'), (3, '-')]   (zip() would stop at 2 items)

list(it.pairwise([1, 4, 9, 16]))           # → [(1, 4), (4, 9), (9, 16)] (Python 3.10+)
[b - a for a, b in it.pairwise([1, 4, 9, 16])]   # → [3, 5, 7] (differences)

list(it.starmap(pow, [(2, 3), (3, 2), (10, 0)]))  # → [8, 9, 1] (unpacks each tuple)

nested = [[1, 2], [3], [], [4, 5]]
list(it.chain.from_iterable(nested))       # → [1, 2, 3, 4, 5] (flatten one level)

list(it.compress("abcdef", [1, 0, 1, 0, 0, 1]))   # → ['a', 'c', 'f'] (keep where True)


# ---------------------------------------------------------
# groupby done right: sort by the SAME key first
# ---------------------------------------------------------
import itertools as it

words = ["apple", "bob", "avocado", "cherry", "banana", "cat"]
first_letter = lambda w: w[0]

# Without sorting, equal keys that are not next to each other form separate groups
[k for k, _ in it.groupby(words, key=first_letter)]
# → ['a', 'b', 'a', 'c', 'b', 'c']

grouped = {
    k: list(g)                             # materialize: g is consumed by the next step
    for k, g in it.groupby(sorted(words, key=first_letter), key=first_letter)
}
grouped
# → {'a': ['apple', 'avocado'], 'b': ['bob', 'banana'], 'c': ['cherry', 'cat']}

# Run-length encoding: here consecutive grouping is exactly what we want
[(k, len(list(g))) for k, g in it.groupby("aaabccdd")]
# → [('a', 3), ('b', 1), ('c', 2), ('d', 2)]


# ===========================================================
# datetime — ISO format, time zones, timestamps
# ===========================================================

# ---------------------------------------------------------
# isoformat / fromisoformat
# ---------------------------------------------------------
from datetime import datetime, date

dt = datetime(2024, 5, 17, 14, 30)
dt.isoformat()                             # → '2024-05-17T14:30:00'
datetime.fromisoformat("2024-05-17T14:30:00")   # → datetime.datetime(2024, 5, 17, 14, 30)
date.fromisoformat("2024-05-17")           # → datetime.date(2024, 5, 17)
# NOTE: Python 3.10 fromisoformat does NOT accept a trailing "Z" -> use "+00:00"


# ---------------------------------------------------------
# Time zones: aware datetimes, fixed offsets, astimezone
# ---------------------------------------------------------
from datetime import datetime, timedelta, timezone

now_utc = datetime.now(timezone.utc)       # aware "now" (has tzinfo)
now_utc.tzinfo                             # → datetime.timezone.utc

cet = timezone(timedelta(hours=1))         # fixed offset UTC+01:00 (no DST rules!)
meeting = datetime(2024, 1, 15, 9, 0, tzinfo=cet)
meeting.isoformat()                        # → '2024-01-15T09:00:00+01:00'
meeting.astimezone(timezone.utc).isoformat()   # → '2024-01-15T08:00:00+00:00'
datetime.fromisoformat("2024-01-15T09:00:00+01:00") == meeting   # → True

# ZoneInfo knows DST rules (Python 3.9+)
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

try:
    warsaw = ZoneInfo("Europe/Warsaw")     # Windows: pip install tzdata
    summer = datetime(2024, 7, 1, 12, 0, tzinfo=warsaw)
    winter = datetime(2024, 1, 1, 12, 0, tzinfo=warsaw)
    summer.utcoffset()                     # → datetime.timedelta(seconds=7200) (CEST, +2h)
    winter.utcoffset()                     # → datetime.timedelta(seconds=3600) (CET, +1h)
    summer.astimezone(timezone.utc).hour   # → 10
except ZoneInfoNotFoundError:
    print("time zone data missing")


# ---------------------------------------------------------
# Naive vs aware datetimes
# ---------------------------------------------------------
from datetime import datetime, timezone

naive = datetime(2024, 5, 17, 12, 0)                       # no tzinfo
aware = datetime(2024, 5, 17, 12, 0, tzinfo=timezone.utc)  # has tzinfo

try:
    aware - naive
except TypeError as e:
    print("TypeError:", e)   # TypeError: can't subtract offset-naive and offset-aware datetimes

aware - naive.replace(tzinfo=timezone.utc)   # → datetime.timedelta(0) (attach a zone first)


# ---------------------------------------------------------
# timestamp / fromtimestamp, replace, weekday, isocalendar
# ---------------------------------------------------------
import calendar
from datetime import datetime, timezone

dt = datetime(2024, 5, 17, 14, 30, tzinfo=timezone.utc)
ts = dt.timestamp()                        # seconds since 1970-01-01 UTC
ts                                         # → 1715956200.0
datetime.fromtimestamp(ts, tz=timezone.utc) == dt   # → True
# datetime.fromtimestamp(ts) without tz= gives LOCAL time (naive)

dt.replace(day=1, hour=0, minute=0)        # → datetime.datetime(2024, 5, 1, 0, 0, tzinfo=datetime.timezone.utc)
dt.weekday()                               # → 4 (Monday=0 ... Sunday=6 -> Friday)
dt.isoweekday()                            # → 5 (Monday=1 ... Sunday=7)
dt.isocalendar().week                      # → 20 (ISO week number)
dt.strftime("%A")                          # → 'Friday' (depends on locale)

calendar.monthrange(2024, 2)               # → (3, 29) (weekday of the 1st, days in month)
calendar.monthrange(2024, 2)[1]            # → 29 (leap year)
calendar.isleap(2023)                      # → False


# ---------------------------------------------------------
# Timing code with time.perf_counter()
# ---------------------------------------------------------
import time

start = time.perf_counter()                # high-resolution clock for measuring
total = sum(i * i for i in range(200_000))
elapsed = time.perf_counter() - start
print(f"took {elapsed * 1000:.1f} ms")
# NOTE: use time.time() for "wall clock" timestamps, perf_counter() for durations
