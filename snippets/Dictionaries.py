
"""
Dictionaries — useful operations
"""


# -------------------------------------------------------
# Creating dictionaries
# -------------------------------------------------------
d = {"a": 1, "b": 2}
d = dict(a=1, b=2)
d = dict([("a", 1), ("b", 2)])
d = {}                           # empty dict

# -------------------------------------------------------
# Accessing values
# -------------------------------------------------------
d["a"]                           # direct access (KeyError if missing)
d.get("a")                       # safe access (None if missing)
d.get("a", 0)                    # default value if missing

# -------------------------------------------------------
# Adding / Updating values
# -------------------------------------------------------
d["c"] = 3
d.update({"d": 4})

# -------------------------------------------------------
# Removing entries
# -------------------------------------------------------
d.pop("a")                       # returns value + removes key
d.pop("a", None)                 # safe pop (no KeyError)
d.popitem()                      # remove last inserted (LIFO)
del d["b"]                       # delete key
d.clear()                        # remove everything

# -------------------------------------------------------
# Checking membership
# -------------------------------------------------------
"a" in d                         # checks *keys*
1 in d.values()                  # check in values

# -------------------------------------------------------
# Looping
# -------------------------------------------------------
for k in d:                      # keys
    print(k)

for v in d.values():             # values
    print(v)

for k, v in d.items():           # key + value
    print(k, v)

# -------------------------------------------------------
# Dictionary comprehensions
# -------------------------------------------------------
squares = {x: x*x for x in range(5)}
even_values = {k: v for k, v in d.items() if v % 2 == 0}

# -------------------------------------------------------
# Merging dictionaries
# -------------------------------------------------------
new = d1 | d2                    # Python 3.9+
d1.update(d2)                    # older versions

# -------------------------------------------------------
# Useful methods
# -------------------------------------------------------
d.keys()
d.values()
d.items()
d.copy()

d.setdefault("x", 0)             # set default if key missing

# -------------------------------------------------------
# Nested dictionaries
# -------------------------------------------------------
students = {
    "Alice": {"age": 20, "grade": "A"},
    "Bob":   {"age": 21, "grade": "B"},
}

students["Alice"]["grade"]


# -------------------------------------------------------
# Building dicts from keys / values
# -------------------------------------------------------
keys = ["a", "b", "c"]
values = [1, 2, 3]

dict(zip(keys, values))          # → {'a': 1, 'b': 2, 'c': 3}
dict.fromkeys(keys, 0)           # → {'a': 0, 'b': 0, 'c': 0}
dict.fromkeys(keys)              # → {'a': None, 'b': None, 'c': None}
# NOTE: dict.fromkeys(keys, []) shares ONE list between all keys
#       -> use {k: [] for k in keys} instead


# -------------------------------------------------------
# Merging: {**a, **b} and in-place |=
# -------------------------------------------------------
a = {"x": 1, "y": 2}
b = {"y": 20, "z": 30}

{**a, **b}                       # → {'x': 1, 'y': 20, 'z': 30}
{**b, **a}                       # → {'y': 2, 'z': 30, 'x': 1}
# right-hand side wins on duplicate keys

a |= b                           # in-place merge (Python 3.9+)
a                                # → {'x': 1, 'y': 20, 'z': 30}


# -------------------------------------------------------
# Sorting by value, top-N
# -------------------------------------------------------
scores = {"Alice": 82, "Bob": 95, "Cara": 71, "Dan": 88}

sorted(scores)                   # → ['Alice', 'Bob', 'Cara', 'Dan']
ranking = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
ranking                          # → [('Bob', 95), ('Dan', 88), ('Alice', 82), ('Cara', 71)]
ranking[:2]                      # → [('Bob', 95), ('Dan', 88)]
dict(ranking)                    # → {'Bob': 95, 'Dan': 88, 'Alice': 82, 'Cara': 71}
max(scores, key=scores.get)      # → 'Bob'


# -------------------------------------------------------
# Inverting a dict (values become keys)
# -------------------------------------------------------
codes = {"PL": "Poland", "DE": "Germany", "FR": "France"}

inverted = {v: k for k, v in codes.items()}
inverted                         # → {'Poland': 'PL', 'Germany': 'DE', 'France': 'FR'}
# NOTE: duplicate values collapse -> the last key wins


# -------------------------------------------------------
# Counting with .get()
# -------------------------------------------------------
words = ["apple", "kiwi", "apple", "plum", "kiwi", "apple"]

counts = {}
for w in words:
    counts[w] = counts.get(w, 0) + 1  # 0 for a key seen the first time

counts                           # → {'apple': 3, 'kiwi': 2, 'plum': 1}
# Good for: quick counts without imports (see also collections.Counter)


# -------------------------------------------------------
# Safe nested access
# -------------------------------------------------------
config = {"db": {"host": "localhost", "port": 5432}}

config.get("db", {}).get("port")          # → 5432
config.get("cache", {}).get("port")       # → None
config.get("cache", {}).get("port", 6379) # → 6379
# config["cache"]["port"] would raise KeyError


# -------------------------------------------------------
# Views are live / deleting while iterating
# -------------------------------------------------------
stock = {"apples": 3, "pears": 0, "plums": 5, "kiwis": 0}

keys_view = stock.keys()          # view, not a copy
stock["figs"] = 2
"figs" in keys_view               # → True (view sees the change)

# for k in stock: del stock[k]   -> RuntimeError: dictionary changed size during iteration
for k in list(stock):             # iterate over a snapshot of the keys
    if stock[k] == 0:
        del stock[k]

stock                             # → {'apples': 3, 'plums': 5, 'figs': 2}
