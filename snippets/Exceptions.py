"""
EXCEPTIONS — catching, raising and defining errors
"""


# ================================================================
# try / except / else / finally
# ================================================================
def parse_age(text):
    try:
        age = int(text)               # code that may fail
    except ValueError:
        print(f"not a number: {text!r}")
        return None
    else:
        print("parsed OK")            # runs only if NO exception happened
        return age
    finally:
        print("done")                 # ALWAYS runs (cleanup: close files, locks...)

parse_age("42")         # prints: parsed OK, done   → 42
parse_age("abc")        # prints: not a number: 'abc', done   → None


# ================================================================
# Multiple except clauses, tuples of exceptions, "as e"
# ================================================================
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:          # most specific first
        return float("inf")
    except (TypeError, ValueError) as e:   # several types handled the same way
        print(f"{type(e).__name__}: {e}")
        return None

safe_divide(10, 4)      # → 2.5
safe_divide(1, 0)       # → inf
safe_divide("1", 2)     # → None (prints: TypeError: unsupported operand ...)

try:
    {}["missing"]
except KeyError as e:
    e.args              # → ('missing',)
    repr(e)             # → "KeyError('missing')"

# NOTE: avoid a bare "except:" -> it also catches KeyboardInterrupt / SystemExit.
#       Use "except Exception:" if you really need a catch-all.


# ================================================================
# raise, bare re-raise, raise ... from e
# ================================================================
def withdraw(balance, amount):
    if amount > balance:
        raise ValueError(f"insufficient funds: {balance} < {amount}")
    return balance - amount

try:
    withdraw(100, 250)
except ValueError as e:
    print(e)            # insufficient funds: 100 < 250


def load_setting(settings, key):
    try:
        return settings[key]
    except KeyError:
        print(f"log: missing {key!r}")
        raise           # bare raise: re-raise the SAME exception after logging

try:
    load_setting({}, "port")
except KeyError as e:
    repr(e)             # → "KeyError('port')"


class ConfigError(Exception):
    pass

def read_port(settings):
    try:
        return int(settings["port"])
    except (KeyError, ValueError) as e:
        raise ConfigError("invalid port setting") from e   # keep the original cause

try:
    read_port({"port": "eighty"})
except ConfigError as e:
    str(e)                       # → 'invalid port setting'
    type(e.__cause__).__name__   # → 'ValueError' (traceback shows both errors)

# "raise X from None" hides the original exception from the traceback


# ================================================================
# Custom exception hierarchy
# ================================================================
class AppError(Exception):
    """Base class for all errors of this application."""

class ValidationError(AppError):
    def __init__(self, field, message):
        super().__init__(f"{field}: {message}")   # sets the str() / args
        self.field = field                        # extra attributes
        self.message = message

class NotFoundError(AppError):
    def __init__(self, resource_id):
        super().__init__(f"resource {resource_id} not found")
        self.resource_id = resource_id

def get_user(users, user_id):
    if not isinstance(user_id, int):
        raise ValidationError("user_id", "must be an int")
    if user_id not in users:
        raise NotFoundError(user_id)
    return users[user_id]

users = {1: "Alice"}

try:
    get_user(users, 7)
except NotFoundError as e:
    e.resource_id       # → 7
    str(e)              # → 'resource 7 not found'

for bad_id in ["7", 99]:
    try:
        get_user(users, bad_id)
    except AppError as e:          # one clause catches the whole family
        print(type(e).__name__, "-", e)
# ValidationError - user_id: must be an int
# NotFoundError - resource 99 not found

issubclass(NotFoundError, AppError)   # → True


# ================================================================
# EAFP vs LBYL
# ================================================================
prices = {"apple": 2.5}

# LBYL — "Look Before You Leap": check first
if "pear" in prices:
    price = prices["pear"]
else:
    price = 0.0

# EAFP — "Easier to Ask Forgiveness than Permission": try, handle failure
try:
    price = prices["pear"]
except KeyError:
    price = 0.0

price                   # → 0.0
# EAFP is the usual Python style; it also avoids race conditions
# (e.g. a file deleted between "exists()" and "open()").


# ================================================================
# assert — internal sanity checks
# ================================================================
def average(values):
    assert len(values) > 0, "values must not be empty"
    return sum(values) / len(values)

average([2, 4])         # → 3.0

try:
    average([])
except AssertionError as e:
    str(e)              # → 'values must not be empty'

# NOTE: "python -O script.py" REMOVES all assert statements.
#       Never use assert to validate user input -> raise ValueError instead.


# ================================================================
# contextlib.suppress — ignore specific exceptions
# ================================================================
import os
import tempfile
from contextlib import suppress

with tempfile.TemporaryDirectory() as tmp:
    missing = os.path.join(tmp, "nope.txt")
    with suppress(FileNotFoundError):  # same as try/except FileNotFoundError: pass
        os.remove(missing)

with suppress(KeyError, IndexError):
    [][0]                              # silently ignored
print("still running")


# ================================================================
# traceback.format_exc() — the full error text as a string
# ================================================================
import traceback

def risky():
    return 1 / 0

try:
    risky()
except ZeroDivisionError:
    tb = traceback.format_exc()        # same text Python prints for uncaught errors
    tb.splitlines()[0]                 # → 'Traceback (most recent call last):'
    tb.splitlines()[-1]                # → 'ZeroDivisionError: division by zero'
    # Good for: writing errors to a log file, sending them in a report


# ================================================================
# Common built-in exceptions
# ================================================================
# Exception           | Typical cause                         | Example
# --------------------|---------------------------------------|---------------------
# ValueError          | right type, wrong value               | int("abc")
# TypeError           | wrong type for an operation           | "1" + 2
# KeyError            | missing dictionary key                | {}["a"]
# IndexError          | list index out of range               | [1, 2][5]
# FileNotFoundError   | file / folder does not exist          | open("missing.txt")
# ZeroDivisionError   | division or modulo by zero            | 1 / 0
# AttributeError      | object has no such attribute          | None.upper()
# StopIteration       | next() on an exhausted iterator       | next(iter([]))

examples = {
    "ValueError": lambda: int("abc"),
    "TypeError": lambda: "1" + 2,
    "KeyError": lambda: {}["a"],
    "IndexError": lambda: [1, 2][5],
    "FileNotFoundError": lambda: open("surely/missing/file.txt"),
    "ZeroDivisionError": lambda: 1 / 0,
    "AttributeError": lambda: None.upper(),
    "StopIteration": lambda: next(iter([])),
}

for expected, func in examples.items():
    try:
        func()
    except Exception as e:
        assert type(e).__name__ == expected
        print(f"{expected:<18} {e}")

# Hierarchy (partial):
# BaseException
#  ├── KeyboardInterrupt, SystemExit   (not caught by "except Exception")
#  └── Exception
#       ├── ArithmeticError -> ZeroDivisionError
#       ├── LookupError     -> KeyError, IndexError
#       ├── OSError         -> FileNotFoundError, PermissionError
#       └── ValueError, TypeError, AttributeError, ...
