

"""
defaultdict, Counter, map(), zip(), lambda, enumerate()
"""


# =====================================================================
# defaultdict — from collections
# Automatically creates a default value for missing keys
# =====================================================================
from collections import defaultdict

# Creates a dict where missing keys start with an empty list
d = defaultdict(list)
d["a"].append(1)
d["a"].append(2)
d["b"].append(3)

# defaultdict(int) → starts all values at 0 (useful for counting)
counts = defaultdict(int)
for char in "banana":
    counts[char] += 1
# {'b':1, 'a':3, 'n':2}

# defaultdict(set) → auto-creates a set (unique values)
groups = defaultdict(set)
groups["fruits"].add("apple")
groups["fruits"].add("banana")

# Good for: grouping, counting, building nested structures
# Example nested defaultdict:
tree = defaultdict(lambda: defaultdict(int))
tree["A"]["B"] = 10


# =====================================================================
# Counter — frequency counting of hashable items
# =====================================================================
from collections import Counter

c = Counter("banana")
# {'a': 3, 'n': 2, 'b': 1}

# most_common()
c.most_common(1)          # [('a', 3)]
c.most_common()           # all sorted by frequency

# update counts
c.update("aa")            # increases 'a' by 2

# subtract
c.subtract("n")           # decreases 'n' by 1

# convert back to list, dict
list(c.elements())
dict(c)


# =====================================================================
# map() — apply a function to each element of an iterable
# =====================================================================

nums = [1, 2, 3]
result = list(map(lambda x: x * 2, nums))   # [2, 4, 6]

# map with built-in function
result = list(map(str, nums))               # converts to strings


# =====================================================================
# zip() — combine multiple iterables into pairs
# =====================================================================

a = [1, 2, 3]
b = ["a", "b", "c"]

pairs = list(zip(a, b))                     # [(1,'a'), (2,'b'), (3,'c')]

# unzip:
nums, letters = zip(*pairs)

# zip stops at the shortest iterable
zip([1,2,3], [10,20])                       # → (1,10), (2,20)


# =====================================================================
# lambda functions — anonymous inline functions
# =====================================================================

# Basic lambda
f = lambda x: x + 10
f(5)                                        # 15

# lambda in map()
list(map(lambda x: x**2, [1, 2, 3]))
# [1, 4, 9]

# =====================================================================
# Sorting with lambda
# =====================================================================

# Sort list of tuples by the second element
pairs = [(1, "b"), (3, "a"), (2, "c")]
sorted_pairs = sorted(pairs, key=lambda x: x[1])

# Sort dict by value
d = {"a": 3, "b": 1, "c": 2}
sorted_by_value = sorted(d.items(), key=lambda x: x[1])

# Sort nested structures
students = [
    {"name": "Alice", "age": 22},
    {"name": "Bob", "age": 20},
    {"name": "Charlie", "age": 23},
]

sorted_students = sorted(students, key=lambda s: s["age"])


# =====================================================================
# lambda as key function
# =====================================================================

# max/min with key=...
words = ["apple", "banana", "kiwi"]
max_len = max(words, key=lambda w: len(w))  # "banana"

# custom comparison
min_abs = min([-5, -2, 3], key=lambda x: abs(x))  #  -2


# =====================================================================
# enumerate() — get index + value when iterating
# =====================================================================

fruits = ["apple", "banana", "cherry"]

for index, fruit in enumerate(fruits):
    print(index, fruit)
# 0 apple
# 1 banana
# 2 cherry

# Start index from 1
for index, fruit in enumerate(fruits, start=1):
    print(index, fruit)


# =====================================================================
# Combined example: enumerate + zip + lambda
# =====================================================================

# Pair each fruit with an index, sorted by string length
fruits = ["kiwi", "watermelon", "lime", "banana"]

indexed_sorted = sorted(
    list(enumerate(fruits)),
    key=lambda x: len(x[1])
)

# Result:
# [(0, 'kiwi'), (2, 'lime'), (3, 'banana'), (1, 'watermelon')]


# =====================================================================
# filter(), any(), all() — testing and selecting items
# =====================================================================

nums = [3, 8, 0, 15, 4]

list(filter(lambda x: x % 2 == 0, nums))    # [8, 0, 4]
list(filter(None, nums))                    # [3, 8, 15, 4]  (None -> drops falsy values)
[x for x in nums if x % 2 == 0]             # same as filter, often more readable

any(x > 10 for x in nums)                   # True  (at least one)
all(x >= 0 for x in nums)                   # True  (every one)
any([])                                     # False
all([])                                     # True  (nothing failed)


# =====================================================================
# sum() / min() / max() with generator expressions and default=
# =====================================================================

prices = {"apple": 2.5, "bread": 4.0, "milk": 3.2}

sum(p for p in prices.values())             # 9.7
sum(1 for p in prices.values() if p > 3)    # 2  (count items matching a condition)
max(prices, key=prices.get)                 # 'bread'
min(len(name) for name in prices)           # 4

empty = []
max(empty, default=0)                       # 0  (max([]) alone raises ValueError)
min((x for x in empty if x > 0), default=None)   # None


# =====================================================================
# functools — reduce, partial, lru_cache
# =====================================================================
from functools import reduce, partial, lru_cache

# reduce: fold a sequence into one value, left to right
reduce(lambda acc, x: acc * x, [1, 2, 3, 4])        # 24  (((1*2)*3)*4)
reduce(lambda acc, x: acc + x, [1, 2, 3], 100)      # 106 (100 is the start value)

# partial: freeze some arguments of a function
int_from_binary = partial(int, base=2)
int_from_binary("1010")                     # 10

def power(base, exp):
    return base ** exp

square = partial(power, exp=2)
square(7)                                   # 49

# lru_cache: remember results of previous calls (memoization)
@lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

fib(80)                                     # 23416728348467685  (instant thanks to cache)
fib.cache_info().hits > 0                   # True
fib.cache_clear()                           # empty the cache


# =====================================================================
# collections.deque — fast appends/pops on both ends
# =====================================================================
from collections import deque

q = deque([1, 2, 3])
q.append(4)                                 # add right
q.appendleft(0)                             # add left
q                                           # deque([0, 1, 2, 3, 4])
q.popleft()                                 # 0  (O(1), list.pop(0) is O(n))
q.pop()                                     # 4
q.rotate(1)                                 # shift right by 1
q                                           # deque([3, 1, 2])

last3 = deque(maxlen=3)                     # keeps only the newest 3 items
for x in range(6):
    last3.append(x)
last3                                       # deque([3, 4, 5], maxlen=3)
# Good for: queues (BFS), sliding windows, "last N lines"


# =====================================================================
# collections.namedtuple — lightweight records
# =====================================================================
from collections import namedtuple

Point = namedtuple("Point", ["x", "y"])
p = Point(3, 4)
p.x + p.y                                   # 7  (access by name)
p[0]                                        # 3  (still a tuple)
x, y = p                                    # unpacking works
p._replace(x=10)                            # Point(x=10, y=4)  (returns a NEW tuple)
p._asdict()                                 # {'x': 3, 'y': 4}


# =====================================================================
# Sorting by multiple keys + operator.itemgetter / attrgetter
# =====================================================================
from operator import itemgetter, attrgetter
from collections import namedtuple

people = [
    {"name": "Bob",   "dept": "IT", "age": 30},
    {"name": "Alice", "dept": "HR", "age": 25},
    {"name": "Cara",  "dept": "IT", "age": 25},
]

# tuple key -> sort by dept, then by age
[p["name"] for p in sorted(people, key=lambda p: (p["dept"], p["age"]))]
# ['Alice', 'Cara', 'Bob']

# mixed order: dept ascending, age DEScending (negate numbers)
[p["name"] for p in sorted(people, key=lambda p: (p["dept"], -p["age"]))]
# ['Alice', 'Bob', 'Cara']

# itemgetter = faster, readable replacement for lambda d: d["key"]
[p["name"] for p in sorted(people, key=itemgetter("age", "name"))]
# ['Alice', 'Cara', 'Bob']

Employee = namedtuple("Employee", ["name", "salary"])
staff = [Employee("Ann", 5000), Employee("Ben", 4200), Employee("Cid", 5000)]
[e.name for e in sorted(staff, key=attrgetter("salary", "name"))]
# ['Ben', 'Ann', 'Cid']
