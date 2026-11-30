# ===========================================================
# Basic string methods
# ===========================================================

s = "  Hello, World!  "

# Stripping whitespace
s.strip()       # "Hello, World!"
s.lstrip()      # strip left side
s.rstrip()      # strip right side

# Changing case
s.lower()
s.upper()
s.title()
s.capitalize()

# Splitting / joining
"one,two,three".split(",")       # → ["one","two","three"]
" ".join(["Python","is","fun"])  # → "Python is fun"

# Finding / replacing
s.find("World")     # returns index or -1
s.replace("World", "Python")

# Starts/ends checking
s.startswith("He")
s.endswith("!")

# Reversing string
s[::-1]

# Removing characters
"abc123".strip("abc")   # removes these chars from both ends

# String formatting
name = "Alice"
age = 21

# old %
"%s is %d years old" % (name, age)

# str.format()
"{} is {} years old".format(name, age)
"{name} is {age}".format(name=name, age=age)

# f-strings (best)
f"{name} is {age} years old"
f"{3.14159:.2f}"       # formatting numbers
# the format specifier :.2f rounds the floating-point number to two
# decimal places using standard rounding half up rules

# ===========================================================
# Regular expressions (regex)
# ===========================================================

import re

text = "My phone is 123-456-789"

# Basic search
# Searches for the pattern anywhere in the string.
# Returns the first Match object found (or None if no match).
re.search(r"\d+", text)    # first number match

# Find all occurrences
# Returns a list of strings containing all matches.
re.findall(r"\d+", text)   # → ["123","456","789"]

# Checks if the entire string matches the pattern
# Returns a Match object if the whole string matches (or None).
re.fullmatch(r"\d+", text, flags=0)

# Matching pattern at start
re.match(r"My", text)

# Substitutes all matches of the pattern
# with the replacement string (repl).
# Returns the string after substitution.
re.sub(r"\d", "X", text)

# Groups
m = re.search(r"(\d{3})-(\d{3})-(\d{3})", text)
m.group(1)     # "123"
m.group(2)     # "456"

# Splits the string by the matches of the pattern.
# Returns a list of strings resulting from the split.
re.split(r"[- ]", text)

# Precompiled pattern (faster)
pattern = re.compile(r"\d{3}")
pattern.findall(text)

# -----------------------------------------------------------
# Regular Expression Quantifiers:
#
# REGULAR EXPRESSION REFERENCE: Quantifiers, Classes, and Sets
#
# Pattern    | Type       | Meaning                                    | Example
# ------------------------------------------------------------------------------------------------
# **Quantifiers**
# *          | Quantifier | 0 or more occurrences                      | r'a*b' matches 'b', 'ab', 'aab'
# +          | Quantifier | 1 or more occurrences                      | r'a+b' matches 'ab', 'aab' (but not 'b')
# ?          | Quantifier | 0 or 1 occurrence (optional)               | r'a?b' matches 'b' or 'ab'
# {n}        | Quantifier | Exactly n occurrences                      | r'a{3}b' matches 'aaab'
# {n,m}      | Quantifier | Between n & m occurrences (inclusive)      | r'a{2,4}b' matches 'aab' to 'aaaab'
# {n,}       | Quantifier | Minimum n occurrences                      | r'a{2,}b' matches 'aab', 'aaab', and so on
# {,m}       | Quantifier | Up to m occurrences                        | r'a{,3}b' matches 'b' up to 'aaab'
#
# **Predefined Character Classes**
# \d         | Class      | Matches any single digit (0-9)                      | r'\d+' matches '100', '5'
# \D         | Class      | Matches any single non-digit                        | r'\D' matches 'a', '!'
# \w         | Class      | Matches any single alphanumeric (A-z, 0-9, _)       | r'\w+' matches 'word', 'id_123'
# \W         | Class      | Matches any single non-alphanumeric character       | r'\W' matches '$', '#'
# \s         | Class      | Matches any single whitespace (space, tab, newline) | r'\s+' matches a sequence of spaces
# \S         | Class      | Matches any single non-whitespace character         | r'\S+' matches 'word'
#
# **Character Sets (Brackets)**
# [abc]      | Set        | Matches any single character: 'a', 'b', or 'c'            | r'[aeiou]' matches a single vowel
# [a-z]      | Set Range  | Matches any single character in the range 'a' through 'z' | r'[A-Z]{3}' matches 'ABC'
# [0-9a-f]   | Set Range  | Matches any single digit or hex letter 'a' through 'f'    | r'[0-9a-f]+' matches a hex string
# [^abc]     | Negated Set| Matches any single character NOT in the set               | r'[^0-9]+' matches a sequence of non-digits
#
# Note: Append '?' to a quantifier to make it lazy (e.g., *? or +?).

# -----------------------------------------------------------
# Examples
re.findall(r"E\d{3}-\d{2}", text_data) # -> ['E404-01']

re.findall(r"([\w.-]+)@", text_data) # -> ['john.doe', 'alice_smith123', 'tech-support']
# it ommits @ since @ is outside of caputing group described by ()

re.findall(r"\$\d+\.\d{2}", text_data) # -> ['$12.99']
# if you want to find special chacarcters such as $ or. use \ or []




# -----------------------------------------------------------
# Greedy and Lazy Maching
# By default, regular expressions are greedy, meaning they try to match the longest possible string. To switch to lazy
# mode (matching the shortest possible string), you append an extra question mark (?)
# to the quantifier (e.g., *?, +?, ??, {n,m}?).


# ===========================================================
# f-string format spec — cheat sheet
# ===========================================================
from datetime import datetime

x = 42
pi = 3.14159
w = 8
name = "Bob"
dt = datetime(2024, 5, 17, 14, 30)

f"{x=}"            # → 'x=42' (debug: name + value, Python 3.8+)
f"{x + 1 = }"      # → 'x + 1 = 43'
f"{name!r}"        # → "'Bob'" (uses repr())

# Alignment: < left, > right, ^ center (width 10)
f"[{name:<10}]"    # → '[Bob       ]'
f"[{name:>10}]"    # → '[       Bob]'
f"[{name:^10}]"    # → '[   Bob    ]'
f"{name:*^20}"     # → '********Bob*********' (custom fill character)
f"[{x:{w}}]"       # → '[      42]' (nested: width taken from a variable)

# Numbers
f"{x:05d}"         # → '00042' (zero padding)
f"{1234567:,}"     # → '1,234,567' (thousands separator)
f"{1234567:_}"     # → '1_234_567'
f"{pi:.2f}"        # → '3.14'
f"{0.256:.1%}"     # → '25.6%' (multiplies by 100)
f"{1234.5:e}"      # → '1.234500e+03' (scientific)
f"{1234.5:.2e}"    # → '1.23e+03'
f"{255:x} {255:b}" # → 'ff 11111111' (hex, binary)
f"{-3:+d} {3:+d}"  # → '-3 +3' (always show sign)

# Dates (same codes as strftime)
f"{dt:%Y-%m-%d}"   # → '2024-05-17'
f"{dt:%d.%m.%Y %H:%M}"  # → '17.05.2024 14:30'

# Table-like output
for item, price in [("coffee", 12.5), ("tea", 8.99)]:
    print(f"{item:<8}{price:>8.2f}")
# coffee     12.50
# tea         8.99


# ===========================================================
# More str methods
# ===========================================================
"key=value=x".partition("=")       # → ('key', '=', 'value=x') (split at FIRST)
"key=value=x".rpartition("=")      # → ('key=value', '=', 'x')
"a/b/c/file.txt".rsplit("/", maxsplit=1)  # → ['a/b/c', 'file.txt']
"7".zfill(3)                       # → '007'
"line1\nline2\r\nline3".splitlines()  # → ['line1', 'line2', 'line3']
"banana".count("a")                # → 3
"Straße".casefold() == "STRASSE".casefold()  # → True (stronger than lower())

"2024".isdigit()                   # → True
"abc".isalpha()                    # → True
"abc123".isalnum()                 # → True
"12.5".isdigit()                   # → False (dot is not a digit)

"img_001.png".removeprefix("img_")  # → '001.png' (Python 3.9+)
"img_001.png".removesuffix(".png")  # → 'img_001'
"report.csv".removesuffix(".txt")   # → 'report.csv' (no match -> unchanged)
# NOTE: "abc123".strip("abc") removes CHARACTERS, removeprefix removes a STRING


# ===========================================================
# textwrap — dedent, shorten, fill
# ===========================================================
import textwrap

def usage():
    return textwrap.dedent("""\
        Usage:
          run --fast
        """)                        # removes the common leading indentation

usage()                            # → 'Usage:\n  run --fast\n'

long_text = "Python is a programming language that lets you work quickly"
textwrap.shorten(long_text, width=30)  # → 'Python is a programming [...]'
textwrap.shorten(long_text, width=30, placeholder="...")  # → 'Python is a programming...'
textwrap.fill(long_text, width=25)
# → 'Python is a programming\nlanguage that lets you\nwork quickly'
print(textwrap.fill(long_text, width=25, initial_indent="> ", subsequent_indent="> "))
# > Python is a programming
# > language that lets you
# > work quickly


# ===========================================================
# Regex — named groups and groupdict()
# ===========================================================
import re

sample = "Order #1042 shipped on 2024-05-17"

m = re.search(r"(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})", sample)
m.group("year")                    # → '2024'
m.groupdict()                      # → {'year': '2024', 'month': '05', 'day': '17'}
m.span()                           # → (23, 33) (start, end of the whole match)


# ===========================================================
# Regex — finditer() with positions
# ===========================================================
import re

sample = "cat bat rat"

for m in re.finditer(r"\w+at", sample):
    print(m.group(), m.span())
# cat (0, 3)
# bat (4, 7)
# rat (8, 11)

[m.start() for m in re.finditer(r"a", sample)]   # → [1, 5, 9]


# ===========================================================
# Regex — flags: IGNORECASE, MULTILINE
# ===========================================================
import re

sample = "Error: disk\nwarning: cpu\nERROR: net"

re.findall(r"^error: (\w+)", sample)                    # → [] (^ = start of the string only)
re.findall(r"^error: (\w+)", sample, re.IGNORECASE)     # → ['disk']
re.findall(r"^error: (\w+)", sample, re.I | re.M)       # → ['disk', 'net']
# re.M (MULTILINE): ^ and $ match at the start/end of EVERY line
# re.S (DOTALL):    . also matches "\n"


# ===========================================================
# Regex — re.sub with a function as replacement
# ===========================================================
import re

sample = "apple 3, pear 10, plum 7"

re.sub(r"\d+", lambda m: str(int(m.group()) * 2), sample)
# → 'apple 6, pear 20, plum 14'

def to_upper(m):
    return m.group(1).upper()

re.sub(r"_(\w)", to_upper, "snake_case_name")   # → 'snakeCaseName'
re.sub(r"(\w+)@(\w+)", r"\2 at \1", "joe@home")  # → 'home at joe' (backreferences)


# ===========================================================
# Regex — lookahead (?=...) and re.escape
# ===========================================================
import re

sample = "100USD 250EUR 75USD"

re.findall(r"\d+(?=USD)", sample)  # → ['100', '75'] (followed by USD, USD not consumed)
re.findall(r"\d+(?!\d|USD)", sample)  # → ['250'] (negative lookahead)

# Password rule: at least one digit AND one uppercase letter, length >= 8
pattern = r"^(?=.*\d)(?=.*[A-Z]).{8,}$"
bool(re.match(pattern, "Secret123"))   # → True
bool(re.match(pattern, "secret123"))   # → False

# re.escape: treat user text literally (., $, ( etc. lose their meaning)
user_text = "1+1=2 (ok?)"
re.escape(user_text)               # → '1\\+1=2\\ \\(ok\\?\\)'
bool(re.search(re.escape(user_text), "result: 1+1=2 (ok?)"))  # → True
