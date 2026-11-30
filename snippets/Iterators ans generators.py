"""
ITERATORS & GENERATORS
"""

# =====================================================================
# ITERATOR PROTOCOL
# To be an iterator, an object MUST implement:
#   1) __iter__()  -> returns the iterator object itself
#   2) __next__()  -> returns next value, or raises StopIteration
# =====================================================================

class MyIterator:
    def __init__(self):
        self.value = 0              # starting state of the iterator

    def __iter__(self):
        return self                 # iterator returns itself

    def __next__(self):
        # This defines how iteration progresses
        if self.value < 5:
            self.value += 1         # update state
            return self.value       # produce next value
        raise StopIteration         # required to stop the loop


# Using the iterator:
it = MyIterator()
for x in it:
    print(x)

# Output:
# 1
# 2
# 3
# 4
# 5

# The FOR loop internally:
#   it_obj = iter(it)
#   while True:
#       try: item = next(it_obj)
#       except StopIteration: break


# =====================================================================
# CUSTOM ITERABLE (separate iterable + iterator)
#
# This is how Python's range() works internally:
# - MyRange is an iterable (has __iter__)
# - MyRangeIterator is the iterator (has __next__)
#
# Advantage:
# Each iteration creates a NEW iterator, so you can loop multiple times.
# =====================================================================

class MyRange:
    def __init__(self, stop):
        self.stop = stop

    def __iter__(self):
        # Every time iter() is called, return a NEW iterator object
        return MyRangeIterator(self.stop)


class MyRangeIterator:
    def __init__(self, stop):
        self.current = 0
        self.stop = stop

    def __iter__(self):
        return self

    def __next__(self):
        # Produce values until reaching stop
        if self.current < self.stop:
            val = self.current
            self.current += 1
            return val
        raise StopIteration


# This works like built-in range():
for x in MyRange(5):
    print(x)

# Output:
# 0 1 2 3 4



# ================================================================
# Generators — functions that use yield
# ================================================================
def countdown(n):
    while n > 0:
        yield n
        n -= 1

# Lazy evaluation, memory efficient


# ================================================================
# Generator expressions
# ================================================================
gen = (x*x for x in range(5))   # similar to list comprehension
next(gen)


# ================================================================
# Using iter() and next()
# ================================================================
lst = [10, 20, 30]
it = iter(lst)

next(it)   # 10
next(it)   # 20
next(it)   # 30
# next(it) -> StopIteration


# ================================================================
# Why generators?
# - lazy (create values on demand)
# - memory efficient (do NOT store full data)
# - single pass only
# ================================================================



# ================================================================
# yield from — delegate to another iterable / generator
# ================================================================
def flatten(nested):
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)   # pass through everything the sub-generator yields
        else:
            yield item

list(flatten([1, [2, [3, 4]], 5]))    # [1, 2, 3, 4, 5]

def numbers_then_letters():
    yield from range(3)               # same as: for x in range(3): yield x
    yield from "ab"

list(numbers_then_letters())          # [0, 1, 2, 'a', 'b']


# ================================================================
# Generator pipeline — read -> filter -> transform
# Each stage is lazy: one item flows through all stages at a time.
# ================================================================
raw_lines = [
    "# sensor log",
    "temp,21.5",
    "",
    "temp,23.0",
    "hum,40",
    "temp,19.5",
]

def read_lines(lines):                # stage 1: source (could be an open file)
    for line in lines:
        yield line.strip()

def only_temps(lines):                # stage 2: filter
    for line in lines:
        if line.startswith("temp,"):
            yield line

def to_float(lines):                  # stage 3: transform
    for line in lines:
        yield float(line.split(",")[1])

pipeline = to_float(only_temps(read_lines(raw_lines)))
list(pipeline)                        # [21.5, 23.0, 19.5]

# Same with generator expressions:
temps = (float(l.split(",")[1]) for l in raw_lines if l.startswith("temp,"))
max(temps)                            # 23.0


# ================================================================
# Infinite generators + itertools.islice
# ================================================================
from itertools import islice

def naturals(start=1):
    n = start
    while True:                       # never ends on its own...
        yield n
        n += 1

list(islice(naturals(), 5))           # [1, 2, 3, 4, 5]  ...so take only what you need
list(islice(naturals(), 10, 13))      # [11, 12, 13]

def squares():
    for n in naturals():
        yield n * n

next(x for x in squares() if x > 50)  # 64  (first match, then stops)


# ================================================================
# iter(callable, sentinel) — call until a value is returned
# ================================================================
import io

stream = io.StringIO("abcdefgh")     # behaves like an open text file

# Call stream.read(3) repeatedly until it returns "" (end of data)
for chunk in iter(lambda: stream.read(3), ""):
    print(chunk)
# abc
# def
# gh

rolls = iter([4, 2, 6, 1, 6, 3])
list(iter(lambda: next(rolls), 6))    # [4, 2]  (stops at the first 6)


# ================================================================
# contextlib.contextmanager — context manager from a generator
# ================================================================
from contextlib import contextmanager

@contextmanager
def tag(name):
    print(f"<{name}>")                # setup   (runs on "with")
    try:
        yield name                    # value bound by "as"
    finally:
        print(f"</{name}>")           # cleanup (runs even if the block raises)

with tag("b") as t:
    print("bold text")
# <b>
# bold text
# </b>

try:
    with tag("i"):
        raise ValueError("boom")
except ValueError:
    pass                              # </i> was still printed


# ================================================================
# Generators are single-pass (exhausted after one use)
# ================================================================
gen = (x * 2 for x in range(3))
list(gen)                             # [0, 2, 4]
list(gen)                             # []  (already consumed!)

# Need several passes? -> store a list, or create a new generator
data = [x * 2 for x in range(3)]
sum(data), max(data)                  # (6, 4)

def doubles(n):
    return (x * 2 for x in range(n))  # factory: fresh generator per call

list(doubles(3)) == list(doubles(3))  # True
