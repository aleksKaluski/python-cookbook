"""
LISTS, TUPLES & SETS — methods, slicing, comprehensions, copying
"""


# ================================================================
# List methods
# ================================================================
nums = [3, 1, 4]

nums.append(1)                  # add one item at the end
nums                            # → [3, 1, 4, 1]
nums.extend([5, 9])             # add many items (append([5, 9]) would nest the list)
nums                            # → [3, 1, 4, 1, 5, 9]
nums.insert(0, 2)               # insert at index
nums                            # → [2, 3, 1, 4, 1, 5, 9]
nums.remove(1)                  # remove FIRST occurrence of a value (ValueError if missing)
nums                            # → [2, 3, 4, 1, 5, 9]
nums.pop()                      # → 9 (remove + return last item)
nums.pop(0)                     # → 2 (remove + return item at index)
nums.index(4)                   # → 1 (position of first match)
nums.count(1)                   # → 1
nums                            # → [3, 4, 1, 5]


# ================================================================
# sort() vs sorted(), reverse(), copy()
# ================================================================
words = ["pear", "Apple", "fig"]

sorted(words)                   # → ['Apple', 'fig', 'pear'] (NEW list; uppercase first)
sorted(words, key=str.lower)    # → ['Apple', 'fig', 'pear']
sorted(words, key=len, reverse=True)  # → ['Apple', 'pear', 'fig']
words                           # → ['pear', 'Apple', 'fig'] (unchanged)

words.sort()                    # sorts IN PLACE and returns None
words                           # → ['Apple', 'fig', 'pear']
words.reverse()                 # in place
words                           # → ['pear', 'fig', 'Apple']
words[::-1]                     # → ['Apple', 'fig', 'pear'] (reversed copy)

backup = words.copy()           # shallow copy (same as words[:] or list(words))
backup is words                 # → False
# NOTE: x = x.sort() sets x to None — a classic bug


# ================================================================
# Slicing: [start:stop:step]
# ================================================================
a = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

a[2:5]                          # → [2, 3, 4] (stop is excluded)
a[:3]                           # → [0, 1, 2]
a[-3:]                          # → [7, 8, 9] (last three)
a[-1]                           # → 9
a[::2]                          # → [0, 2, 4, 6, 8] (every second)
a[1::2]                         # → [1, 3, 5, 7, 9]
a[::-1]                         # → [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
a[8:2:-2]                       # → [8, 6, 4]
a[100:]                         # → [] (slices never raise IndexError)

b = [0, 1, 2, 3, 4]
b[1:3] = ["x", "y", "z"]        # slice assignment can change the length
b                               # → [0, 'x', 'y', 'z', 3, 4]
del b[1:4]                      # delete a slice
b                               # → [0, 3, 4]
b[:] = []                       # empty the list in place (same as b.clear())
b                               # → []


# ================================================================
# Comprehensions
# ================================================================
nums = [1, 2, 3, 4, 5, 6]

[n * n for n in nums]                      # → [1, 4, 9, 16, 25, 36]
[n for n in nums if n % 2 == 0]            # → [2, 4, 6] (filter: if at the END)
["even" if n % 2 == 0 else "odd" for n in nums[:3]]   # → ['odd', 'even', 'odd'] (if/else at the FRONT)

matrix = [[1, 2, 3], [4, 5, 6]]
[[row[i] for row in matrix] for i in range(3)]   # → [[1, 4], [2, 5], [3, 6]] (transpose)
[x for row in matrix for x in row]         # → [1, 2, 3, 4, 5, 6] (flatten: loops in for-order)
[(x, y) for x in "ab" for y in (1, 2)]     # → [('a', 1), ('a', 2), ('b', 1), ('b', 2)]


# ================================================================
# Shallow vs deep copy, the [[0] * 3] * 3 pitfall
# ================================================================
import copy

grid = [[1, 2], [3, 4]]
shallow = grid.copy()           # new outer list, SAME inner lists
deep = copy.deepcopy(grid)      # everything copied recursively

grid[0][0] = 99
shallow[0][0]                   # → 99 (shared inner list changed)
deep[0][0]                      # → 1

bad = [[0] * 3] * 3             # 3 references to ONE inner list
bad[0][0] = 1
bad                             # → [[1, 0, 0], [1, 0, 0], [1, 0, 0]]

good = [[0] * 3 for _ in range(3)]   # 3 separate inner lists
good[0][0] = 1
good                            # → [[1, 0, 0], [0, 0, 0], [0, 0, 0]]


# ================================================================
# Unpacking
# ================================================================
first, *rest = [1, 2, 3, 4]
first, rest                     # → (1, [2, 3, 4])
*init, last = [1, 2, 3, 4]
init, last                      # → ([1, 2, 3], 4)
head, *_, tail = "python"       # works with any iterable
head + tail                     # → 'pn'

a, b = 1, 2
a, b = b, a                     # swap without a temp variable
(a, b)                          # → (2, 1)

for name, (x, y) in [("p1", (0, 1)), ("p2", (2, 3))]:
    print(name, x + y)          # nested unpacking in a loop
# p1 1
# p2 5

[*"ab", *[1, 2]]                # → ['a', 'b', 1, 2]


# ================================================================
# Tuples
# ================================================================
t = (1, 2, 3)
try:
    t[0] = 10                   # tuples are immutable
except TypeError as e:
    print("TypeError:", e)      # TypeError: 'tuple' object does not support item assignment

type((1))                       # → <class 'int'> (just parentheses)
type((1,))                      # → <class 'tuple'> (the comma makes the tuple)
point = 3, 4                    # parentheses are optional
point                           # → (3, 4)

# Tuples are hashable (if their items are) -> usable as dict keys / set items
distances = {("WAW", "KRK"): 250, ("WAW", "GDN"): 300}
distances[("WAW", "KRK")]       # → 250
t.count(2), t.index(3)          # → (1, 2) (the only two tuple methods)


# ================================================================
# Sets — unique, unordered items
# ================================================================
a = {1, 2, 3, 4}
b = {3, 4, 5}

a | b                           # → {1, 2, 3, 4, 5} (union)
a & b                           # → {3, 4} (intersection)
a - b                           # → {1, 2} (difference)
a ^ b                           # → {1, 2, 5} (symmetric difference: in one, not both)
{1, 2}.issubset(a)              # → True (same as {1, 2} <= a)
a.issuperset({1, 2})            # → True
a.isdisjoint({7, 8})            # → True (no common items)

s = set()                       # empty set ({} is an empty DICT!)
s.add(1)
s.update([2, 3])
s.discard(10)                   # no error if missing (remove() raises KeyError)
s                               # → {1, 2, 3}

{c for c in "mississippi"} == {"m", "i", "s", "p"}   # → True (set comprehension)

frozen = frozenset({"read", "write"})   # immutable set -> hashable
{frozen: "rw"}[frozenset({"write", "read"})]   # → 'rw'


# ================================================================
# Dedupe while preserving order
# ================================================================
items = ["b", "a", "b", "c", "a"]

list(set(items))                # unique, but order is NOT guaranteed
list(dict.fromkeys(items))      # → ['b', 'a', 'c'] (dict keeps insertion order)


# ================================================================
# bisect — search / insert in a SORTED list
# ================================================================
import bisect

scores = [10, 20, 30, 40]
bisect.bisect_left(scores, 30)  # → 2 (index where 30 is / would go)
bisect.bisect_right(scores, 30) # → 3 (index AFTER existing 30s)
bisect.insort(scores, 25)       # insert and keep the list sorted
scores                          # → [10, 20, 25, 30, 40]

def grade(score, cutoffs=(50, 70, 90), letters="FCBA"):
    return letters[bisect.bisect(cutoffs, score)]

[grade(s) for s in (45, 70, 89, 95)]   # → ['F', 'B', 'B', 'A']


# ================================================================
# Membership cost: list vs set / dict
# ================================================================
# x in list  -> O(n): checks items one by one
# x in set   -> O(1): hash lookup (same for dict keys)
# -> convert to a set first if you test membership many times
allowed = set(["png", "jpg", "gif"])
"jpg" in allowed                # → True
