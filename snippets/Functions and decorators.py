"""
FUNCTIONS & DECORATORS — arguments, scope, closures, decorators
"""


# ================================================================
# Defaults and keyword arguments
# ================================================================
def greet(name, greeting="Hello", punct="!"):
    return f"{greeting}, {name}{punct}"

greet("Ann")                          # → 'Hello, Ann!'
greet("Ann", "Hi")                    # → 'Hi, Ann!' (positional)
greet("Ann", punct="?")               # → 'Hello, Ann?' (keyword: skip the middle one)
greet(punct=".", name="Ann")          # → 'Hello, Ann.' (any order with keywords)


# ================================================================
# Mutable default pitfall and the None fix
# ================================================================
def add_bad(item, bucket=[]):         # the list is created ONCE, at definition time
    bucket.append(item)
    return bucket

add_bad(1)                            # → [1]
add_bad(2)                            # → [1, 2]  (same list reused!)

def add_good(item, bucket=None):
    if bucket is None:
        bucket = []                   # new list on every call
    bucket.append(item)
    return bucket

add_good(1)                           # → [1]
add_good(2)                           # → [2]


# ================================================================
# *args, **kwargs, keyword-only (*), positional-only (/)
# ================================================================
def total(*args):                     # any number of positional args -> tuple
    return sum(args)

total(1, 2, 3)                        # → 6

def describe(**kwargs):               # any number of keyword args -> dict
    return ", ".join(f"{k}={v}" for k, v in kwargs.items())

describe(color="red", size=3)         # → 'color=red, size=3'

def connect(host, port=80, *, timeout=5, retries=1):   # after * : keyword-only
    return f"{host}:{port} t={timeout} r={retries}"

connect("example.com", timeout=10)    # → 'example.com:80 t=10 r=1'
# connect("example.com", 80, 10)     -> TypeError (timeout must be named)

def power(base, exp, /):              # before / : positional-only
    return base ** exp

power(2, 10)                          # → 1024
# power(base=2, exp=10)              -> TypeError

def everything(a, /, b, *args, c, **kwargs):
    return a, b, args, c, kwargs

everything(1, 2, 3, 4, c=5, d=6)      # → (1, 2, (3, 4), 5, {'d': 6})

# Unpacking in calls
nums = [2, 3]
opts = {"timeout": 1, "retries": 3}
power(*nums)                          # → 8 (same as power(2, 3))
connect("db.local", **opts)           # → 'db.local:80 t=1 r=3'


# ================================================================
# Returning multiple values / tuple unpacking
# ================================================================
def min_max_mean(values):
    return min(values), max(values), sum(values) / len(values)   # returns a tuple

lo, hi, mean = min_max_mean([4, 8, 6])
(lo, hi, mean)                        # → (4, 8, 6.0)
_, hi, _ = min_max_mean([1, 5])       # _ = "ignore this value"
hi                                    # → 5


# ================================================================
# Type hints (Python 3.10 syntax) and docstrings
# ================================================================
from typing import Callable

def find_user(users: dict[int, str], user_id: int) -> str | None:
    """Return the user name for user_id, or None if it does not exist.

    Args:
        users: mapping of id -> name.
        user_id: id to look up.
    """
    return users.get(user_id)

def apply_all(funcs: list[Callable[[int], int]], value: int) -> list[int]:
    return [f(value) for f in funcs]

find_user({1: "Ann"}, 1)              # → 'Ann'
find_user({1: "Ann"}, 2)              # → None
apply_all([abs, lambda x: x * 2], -3) # → [3, -6]
find_user.__annotations__["return"]   # → str | None
find_user.__doc__.splitlines()[0]     # → 'Return the user name for user_id, or None if it does not exist.'
# NOTE: hints are NOT enforced at runtime; use mypy / pyright to check them.


# ================================================================
# Scope: global, nonlocal, closures
# ================================================================
counter = 0

def increment():
    global counter                    # rebind the module-level name
    counter += 1

increment()
increment()
counter                               # → 2

def make_counter():
    count = 0                         # enclosing scope
    def step():
        nonlocal count                # rebind the enclosing variable
        count += 1
        return count
    return step

c1 = make_counter()
c1(), c1(), c1()                      # → (1, 2, 3)
c2 = make_counter()
c2()                                  # → 1 (each closure has its own state)

def make_multiplier(n):
    return lambda x: x * n            # closure "remembers" n

triple = make_multiplier(3)
triple(5)                             # → 15

# Late-binding pitfall: closures in a loop see the LAST value
funcs = [lambda: i for i in range(3)]
[f() for f in funcs]                  # → [2, 2, 2]
funcs = [lambda i=i: i for i in range(3)]   # default argument captures each value
[f() for f in funcs]                  # → [0, 1, 2]


# ================================================================
# Functions are objects (pass, return, store)
# ================================================================
def shout(text):
    return text.upper() + "!"

def whisper(text):
    return text.lower() + "..."

def speak(style, text):               # function passed as an argument
    return style(text)

speak(shout, "hi")                    # → 'HI!'
speak(whisper, "HI")                  # → 'hi...'

operations = {                        # dispatch table: name -> function
    "add": lambda a, b: a + b,
    "sub": lambda a, b: a - b,
    "max": max,
}
operations["sub"](10, 4)              # → 6
operations["max"](10, 4)              # → 10
shout.__name__                        # → 'shout'
sorted(["bb", "a", "ccc"], key=len)   # → ['a', 'bb', 'ccc'] (len passed as key)


# ================================================================
# Decorators — simple
# A decorator takes a function and returns a new (wrapped) function.
# ================================================================
def loud(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return result.upper()
    return wrapper

@loud                                 # same as: hello = loud(hello)
def hello(name):
    """Say hello."""
    return f"hello {name}"

hello("ann")                          # → 'HELLO ANN'
hello.__name__                        # → 'wrapper' (metadata lost -> use functools.wraps)


# ================================================================
# Decorators — with functools.wraps
# ================================================================
import functools

def logged(func):
    @functools.wraps(func)            # copies __name__, __doc__, ... from func
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}{args}")
        return func(*args, **kwargs)
    return wrapper

@logged
def add(a, b):
    """Add two numbers."""
    return a + b

add(2, 3)                             # → 5 (prints: calling add(2, 3))
add.__name__                          # → 'add'
add.__doc__                           # → 'Add two numbers.'
add.__wrapped__(2, 3)                 # → 5 (original, undecorated function)


# ================================================================
# Decorators — with arguments (a decorator factory)
# ================================================================
import functools

def repeat(times):                    # 1) takes the arguments
    def decorator(func):              # 2) takes the function
        @functools.wraps(func)
        def wrapper(*args, **kwargs): # 3) runs on every call
            return [func(*args, **kwargs) for _ in range(times)]
        return wrapper
    return decorator

@repeat(times=3)
def roll():
    return "dice"

roll()                                # → ['dice', 'dice', 'dice']


# ================================================================
# Decorators — timing
# ================================================================
import functools
import time

def timed(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            print(f"{func.__name__} took {elapsed * 1000:.2f} ms")
    return wrapper

@timed
def slow_sum(n):
    return sum(range(n))

slow_sum(100_000)                     # → 4999950000 (prints: slow_sum took ... ms)


# ================================================================
# Decorators — stacking (applied bottom-up)
# ================================================================
import functools

def bold(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return f"<b>{func(*args, **kwargs)}</b>"
    return wrapper

def italic(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return f"<i>{func(*args, **kwargs)}</i>"
    return wrapper

@bold                                 # applied second (outer)
@italic                               # applied first  (inner)
def title(text):
    return text

title("Hi")                           # → '<b><i>Hi</i></b>'
# same as: title = bold(italic(title))
