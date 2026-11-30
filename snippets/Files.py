# ===========================================================
# Reading and writing CSV
# ===========================================================

import csv

# Reading CSV
with open("data.csv", newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    for row in reader:
        print(row)

# Reading into dictionaries (header → keys)
with open("data.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        print(row["name"], row["age"])

# Writing CSV
data = [
    ["name", "age"],
    ["Alice", 20],
    ["Bob", 30],
]

with open("out.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerows(data)

# Writing dicts
rows = [
    {"name": "Alice", "age": 20},
    {"name": "Bob", "age": 30},
]

with open("out.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["name","age"])
    writer.writeheader()
    writer.writerows(rows)

# ===========================================================
# Reading / Writing TXT
# ===========================================================

# Reading TXT file (entire content as a single string)
with open("document.txt", "r", encoding="utf-8") as f:
    text_content = f.read()

# Reading TXT file (content as a list of lines)
with open("document.txt", "r", encoding="utf-8") as f:
    lines_list = f.readlines()
    # Optional: Strip newline characters from each line
    # lines_list = [line.strip() for line in lines_list]

# if you fail to open a file with "r" mode FileNotFoundError is raised!


# Writing TXT file (overwrites the file)
output_content = "This is the first line.\n" + "This is the second line."
with open("output.txt", "w", encoding="utf-8") as f:
    f.write(output_content)

# Appending to a TXT file (adds to the end)
append_content = "\nThis line is appended."
with open("output.txt", "a", encoding="utf-8") as f:
    f.write(append_content)

# ===========================================================
# Reading / Writing JSON
# ===========================================================

import json

# Reading JSON file
with open("data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Writing JSON (pretty)
with open("out.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False)

# Converting Python <-> JSON strings
json_str = json.dumps(data)       # Python → JSON string
py_obj = json.loads(json_str)     # JSON string → Python object




# ===========================================================
# Temporary files and folders (tempfile)
# ===========================================================
# Every example below works inside a TemporaryDirectory,
# so running it leaves no files behind.

import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:     # folder deleted after the block
    path = Path(tmp) / "notes.txt"
    path.write_text("hello", encoding="utf-8")
    path.exists()                              # → True
path.exists()                                  # → False (folder is gone)

# Single temporary file (deleted on close by default)
with tempfile.NamedTemporaryFile("w+", suffix=".txt", encoding="utf-8") as f:
    f.write("scratch data")
    f.seek(0)                                  # go back to the start to read
    f.read()                                   # → 'scratch data'
# NOTE (Windows): the file cannot be reopened by name while it is open;
#                 write inside a TemporaryDirectory instead.


# ===========================================================
# Reading large files line by line
# ===========================================================
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "log.txt"
    path.write_text("start\nERROR disk full\nok\nERROR timeout\n", encoding="utf-8")

    # "for line in f" reads ONE line at a time -> constant memory
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            if line.startswith("ERROR"):
                print(line_no, line.rstrip("\n"))
    # 2 ERROR disk full
    # 4 ERROR timeout

    with open(path, encoding="utf-8") as f:
        n_lines = sum(1 for _ in f)            # count lines without loading the file
    n_lines                                    # → 4


# ===========================================================
# CSV from Excel (European locale): ";" and BOM
# ===========================================================
import csv
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "excel.csv"

    rows = [["name", "price"], ["Kawa", "12,50"], ["Herbata", "8,99"]]
    # utf-8-sig writes a BOM -> Excel detects UTF-8 (Polish letters display correctly)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";").writerows(rows)

    path.read_bytes()[:3]                      # → b'\xef\xbb\xbf' (the BOM)

    # utf-8-sig on reading strips the BOM (plain utf-8 gives '\ufeffname')
    with open(path, newline="", encoding="utf-8-sig") as f:
        data = list(csv.DictReader(f, delimiter=";"))
    data[0]                                    # → {'name': 'Kawa', 'price': '12,50'}
    float(data[0]["price"].replace(",", "."))  # → 12.5 (decimal comma -> dot)


# ===========================================================
# JSON with non-serializable values (default=str)
# ===========================================================
import json
from datetime import date
from decimal import Decimal

record = {"day": date(2024, 5, 17), "total": Decimal("19.99"), "tags": {"a"}}

# json.dumps(record) -> TypeError: Object of type date is not JSON serializable
json.dumps(record, default=str)
# → '{"day": "2024-05-17", "total": "19.99", "tags": "{\'a\'}"}'

def to_json(obj):                              # custom converter
    if isinstance(obj, set):
        return sorted(obj)
    if isinstance(obj, date):
        return obj.isoformat()
    return str(obj)

json.dumps(record, default=to_json)
# → '{"day": "2024-05-17", "total": "19.99", "tags": ["a"]}'


# ===========================================================
# pickle — save any Python object to a file
# ===========================================================
# WARNING: never unpickle data from an untrusted source (it can run code).
import pickle
import tempfile
from pathlib import Path

model = {"weights": [0.1, 0.2], "labels": ("cat", "dog")}

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "model.pkl"
    with open(path, "wb") as f:                # binary mode!
        pickle.dump(model, f)
    with open(path, "rb") as f:
        loaded = pickle.load(f)

loaded == model                                # → True
pickle.loads(pickle.dumps([1, 2]))             # → [1, 2] (in-memory bytes)


# ===========================================================
# Binary read / write ("rb" / "wb")
# ===========================================================
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "data.bin"
    with open(path, "wb") as f:
        f.write(bytes([0, 255, 16]))           # write raw bytes
        f.write("zażółć".encode("utf-8"))      # str -> bytes

    with open(path, "rb") as f:
        header = f.read(3)                     # read N bytes
        rest = f.read()

header                                         # → b'\x00\xff\x10'
list(header)                                   # → [0, 255, 16]
rest.decode("utf-8")                           # → 'zażółć'
len(rest)                                      # → 10 (Polish letters take 2 bytes each)


# ===========================================================
# print(..., file=f) — print straight into a file
# ===========================================================
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "report.txt"
    with open(path, "w", encoding="utf-8") as f:
        print("Report", file=f)
        print("a", "b", 3, sep=" | ", file=f)  # sep/end work as usual
    path.read_text(encoding="utf-8")           # → 'Report\na | b | 3\n'


# ===========================================================
# Unknown encodings: errors="replace" / "ignore"
# ===========================================================
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "legacy.txt"
    path.write_bytes("Łódź".encode("cp1250"))  # file saved by old Windows software

    # open(path, encoding="utf-8").read() -> UnicodeDecodeError
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    text.count("\ufffd")                       # → 3 (each bad byte -> U+FFFD replacement char)
    text.replace("\ufffd", "?")                # → '??d?'
    with open(path, encoding="utf-8", errors="ignore") as f:
        f.read()                               # → 'd'
    with open(path, encoding="cp1250") as f:   # correct encoding, if you know it
        f.read()                               # → 'Łódź'
