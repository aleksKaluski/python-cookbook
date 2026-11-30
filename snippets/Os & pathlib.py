"""
OS MODULE & PATHLIB — Working with files, paths and the filesystem
"""

# =====================================================================
# os module — low-level interaction with the operating system
# =====================================================================

import os


# ---------------------------------------------------------
# Current working directory
# ---------------------------------------------------------

os.getcwd()
# Returns current working directory

os.chdir("path/to/folder")
# Change current working directory


# ---------------------------------------------------------
# Listing files and directories
# ---------------------------------------------------------

os.listdir(".")
# List files and folders in a directory

os.scandir(".")
# Iterator with file info (faster, more detailed)


# ---------------------------------------------------------
# Creating and removing directories
# ---------------------------------------------------------

os.mkdir("new_folder")
# Create a single directory

os.makedirs("a/b/c")
# Create nested directories

os.rmdir("new_folder")
# Remove empty directory

os.removedirs("a/b/c")
# Remove nested empty directories


# ---------------------------------------------------------
# File and path operations
# ---------------------------------------------------------

os.path.exists("file.txt")
# Check if path exists

os.path.isfile("file.txt")
os.path.isdir("folder")

os.path.abspath("file.txt")
# Absolute path

os.path.join("folder", "file.txt")
# OS-independent path creation

os.path.basename("/a/b/file.txt")   # file.txt
os.path.dirname("/a/b/file.txt")    # /a/b

os.path.getsize("file.txt")
# File size in bytes


# ---------------------------------------------------------
# Environment variables
# ---------------------------------------------------------

os.environ
# Access environment variables

os.getenv("HOME")
# Get specific variable


# ---------------------------------------------------------
# Running system commands
# ---------------------------------------------------------

os.system("ls")
# Run shell command (simple, not recommended for complex tasks)


# =====================================================================
# pathlib — modern, object-oriented path handling (RECOMMENDED)
# =====================================================================

from pathlib import Path


# ---------------------------------------------------------
# Creating Path objects
# ---------------------------------------------------------

p = Path("data/file.txt")
# Path object (works on all OS)

Path.home()
# User home directory

Path.cwd()
# Current working directory


# ---------------------------------------------------------
# Path properties
# ---------------------------------------------------------

p.name          # file.txt
p.stem          # file
p.suffix        # .txt
p.parent        # data/


# ---------------------------------------------------------
# Checking paths
# ---------------------------------------------------------

p.exists()
p.is_file()
p.is_dir()


# ---------------------------------------------------------
# Creating directories
# ---------------------------------------------------------

Path("new_dir").mkdir()
# Create directory

Path("a/b/c").mkdir(parents=True, exist_ok=True)
# Create nested dirs safely


# ---------------------------------------------------------
# Listing directory contents
# ---------------------------------------------------------

for file in Path(".").iterdir():
    print(file)

# Recursive search
Path(".").rglob("*.py")


# ---------------------------------------------------------
# Reading & writing files
# ---------------------------------------------------------

p.read_text()
p.write_text("Hello world")

p.read_bytes()
p.write_bytes(b"binary data")


# ---------------------------------------------------------
# Joining paths (NO os.path.join needed!)
# ---------------------------------------------------------

data_file = Path("data") / "file.txt"


# ---------------------------------------------------------
# Resolving absolute paths
# ---------------------------------------------------------

p.resolve()
# Absolute normalized path


# ---------------------------------------------------------
# Deleting files and folders
# ---------------------------------------------------------

p.unlink()
# Delete file

Path("empty_dir").rmdir()
# Delete empty directory


# =====================================================================
# os vs pathlib (exam-important comparison)
# =====================================================================

# os:
# - procedural (functions)
# - older
# - still widely used

# pathlib:
# - object-oriented
# - cleaner syntax
# - recommended for new code
# - cross-platform by design


# =====================================================================
# Typical exam use-cases
# =====================================================================

# Check if file exists and read it
p = Path("data.txt")
if p.exists():
    content = p.read_text()

# Create directory and save file
out = Path("results")
out.mkdir(exist_ok=True)
(out / "output.txt").write_text("Done")


# =====================================================================
# subprocess — run external programs (replacement for os.system)
# =====================================================================

import subprocess
import sys

# List of arguments, no shell -> safe with spaces/quotes in arguments.
# sys.executable = the current Python, so this works on Windows and Linux.
result = subprocess.run(
    [sys.executable, "-c", "print('hi')"],
    capture_output=True,    # collect stdout / stderr
    text=True,              # str instead of bytes
    check=True,             # raise CalledProcessError if exit code != 0
)
result.returncode           # → 0
result.stdout               # → 'hi\n'

# Handling a failing command
try:
    subprocess.run(
        [sys.executable, "-c", "import sys; sys.exit(3)"],
        capture_output=True, text=True, check=True,
    )
except subprocess.CalledProcessError as e:
    print("failed with code", e.returncode)   # failed with code 3

# Without check=True: no exception, inspect returncode yourself
r = subprocess.run([sys.executable, "-c", "import sys; sys.exit(1)"])
r.returncode                # → 1
# NOTE: avoid shell=True with user input (shell injection)


# =====================================================================
# shutil — high-level file operations
# =====================================================================

# ---------------------------------------------------------
# copy2, move, make_archive, rmtree
# ---------------------------------------------------------
import shutil
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    src = root / "a.txt"
    src.write_text("data", encoding="utf-8")

    shutil.copy2(src, root / "b.txt")          # copy file + metadata (mtime)
    (root / "backup").mkdir()
    shutil.move(str(root / "b.txt"), str(root / "backup"))  # move into folder
    (root / "backup" / "b.txt").exists()       # → True

    shutil.copytree(root / "backup", root / "backup2")  # copy whole folder

    archive = shutil.make_archive(str(root / "bundle"), "zip", str(root / "backup"))
    Path(archive).name                         # → 'bundle.zip'

    shutil.rmtree(root / "backup2")            # delete folder WITH contents
    sorted(p.name for p in root.iterdir())     # → ['a.txt', 'backup', 'bundle.zip']


# ---------------------------------------------------------
# which, disk_usage
# ---------------------------------------------------------
import shutil

shutil.which("python3") or shutil.which("python")   # full path of program, or None
shutil.which("surely-not-a-real-program")           # → None

usage = shutil.disk_usage(".")                 # named tuple: total, used, free (bytes)
print(f"free: {usage.free / 1024**3:.1f} GB")


# =====================================================================
# os.walk — visit every folder in a tree
# =====================================================================

import os
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "src" / "utils").mkdir(parents=True)
    (Path(tmp) / "src" / "main.py").write_text("")
    (Path(tmp) / "src" / "utils" / "io.py").write_text("")
    (Path(tmp) / "README.md").write_text("")

    for dirpath, dirnames, filenames in os.walk(tmp):
        dirnames.sort()                        # in-place: controls walk order
        rel = os.path.relpath(dirpath, tmp)
        print(rel, sorted(filenames))
    # . ['README.md']
    # src ['main.py']
    # src/utils ['io.py']     (src\utils on Windows)

    # Collect all .py files
    py_files = [
        os.path.join(d, f) for d, _, files in os.walk(tmp) for f in files if f.endswith(".py")
    ]
    len(py_files)                              # → 2


# =====================================================================
# pathlib — more useful Path methods
# =====================================================================

# ---------------------------------------------------------
# Changing parts of a path (pure, no filesystem access)
# ---------------------------------------------------------
from pathlib import Path, PurePosixPath

p = PurePosixPath("/data/raw/report.csv")      # PurePosixPath -> same output on every OS
p.with_suffix(".json")                         # → PurePosixPath('/data/raw/report.json')
p.with_name("summary.csv")                     # → PurePosixPath('/data/raw/summary.csv')
p.with_stem("report_v2")                      # → PurePosixPath('/data/raw/report_v2.csv') (3.9+)
p.relative_to("/data")                         # → PurePosixPath('raw/report.csv')
p.parts                                        # → ('/', 'data', 'raw', 'report.csv')
p.parents[1]                                   # → PurePosixPath('/data')
# p.relative_to("/other") -> ValueError (not a sub-path)


# ---------------------------------------------------------
# stat, glob vs rglob, touch, unlink
# ---------------------------------------------------------
import tempfile
from datetime import datetime
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "sub").mkdir()
    (root / "a.txt").write_text("hello", encoding="utf-8")
    (root / "sub" / "b.txt").touch()           # create empty file (or update mtime)

    info = (root / "a.txt").stat()
    info.st_size                               # → 5 (bytes)
    datetime.fromtimestamp(info.st_mtime)      # last modification time

    sorted(p.name for p in root.glob("*.txt"))   # → ['a.txt'] (this folder only)
    sorted(p.name for p in root.rglob("*.txt"))  # → ['a.txt', 'b.txt'] (recursive)
    sorted(p.name for p in root.glob("**/*.txt"))  # → ['a.txt', 'b.txt'] (same as rglob)

    target = root / "a.txt"
    if target.exists():                        # LBYL style
        target.unlink()
    target.unlink(missing_ok=True)             # no error if missing (Python 3.8+)
    target.exists()                            # → False


# =====================================================================
# Environment variables with defaults
# =====================================================================

import os

os.environ.get("APP_MODE", "development")      # default if the variable is not set
os.environ.get("SURELY_NOT_SET_123")           # → None
os.environ["MY_FLAG"] = "1"                    # set (only for this process + children)
os.environ.get("MY_FLAG") == "1"               # → True (values are always strings)
int(os.environ.get("MY_APP_WORKERS", "4"))     # → 4 (convert yourself)
del os.environ["MY_FLAG"]
# os.environ["MISSING"] -> KeyError
