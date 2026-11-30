"""
LOGGING & ARGPARSE — script structure, logs and command-line arguments
"""


# ================================================================
# Script entry point: if __name__ == "__main__"
# ================================================================
import sys

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv   # sys.argv[0] is the script name
    if not argv:
        print("usage: tool.py NAME")
        return 2                    # non-zero exit code = error
    print(f"hello {argv[0]}")
    return 0                        # 0 = success

main(["Ann"])                       # → 0 (prints: hello Ann)
main([])                            # → 2

# In a real script:
# if __name__ == "__main__":        # True only when the file is RUN, not imported
#     sys.exit(main())              # exit code goes back to the shell ($? / %ERRORLEVEL%)
#
# sys.exit(1) raises SystemExit -> it can be caught, finally blocks still run
try:
    sys.exit(3)
except SystemExit as e:
    e.code                          # → 3


# ================================================================
# logging basics — basicConfig, getLogger, the five levels
# ================================================================
import logging

logging.basicConfig(
    level=logging.INFO,             # show INFO and above
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    datefmt="%H:%M:%S",
    force=True,                     # replace any earlier config (Python 3.8+)
)
log = logging.getLogger(__name__)   # one logger per module; name shows in output

log.debug("hidden: below INFO")     # 10 DEBUG    - details for debugging
log.info("server started")          # 20 INFO     - normal events
log.warning("disk 85% full")        # 30 WARNING  - something unexpected (default level)
log.error("upload failed")          # 40 ERROR    - an operation failed
log.critical("database down")       # 50 CRITICAL - the program may not continue

user, n = "ann", 3
log.info("user %s uploaded %d files", user, n)   # lazy %-formatting: built only if shown
# NOTE: when arguments are passed, write a literal % as %%

logging.getLevelName(logging.WARNING)   # → 'WARNING'
log.isEnabledFor(logging.DEBUG)         # → False
# NOTE: print() is for program output, logging for diagnostics
#       (levels, timestamps, can go to files, can be switched off).


# ================================================================
# Logging to a file + logger.exception()
# ================================================================
import logging
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    log_path = Path(tmp) / "app.log"

    file_log = logging.getLogger("cookbook.file_demo")
    file_log.setLevel(logging.DEBUG)
    file_log.propagate = False      # do not also send records to the root logger

    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(levelname)s | %(message)s"))
    file_log.addHandler(handler)

    file_log.debug("debug goes to the file too")
    try:
        1 / 0
    except ZeroDivisionError:
        file_log.exception("calculation failed")   # ERROR level + full traceback

    # Close the handler before the folder is deleted (required on Windows)
    file_log.removeHandler(handler)
    handler.close()

    lines = log_path.read_text(encoding="utf-8").splitlines()
    lines[0]                        # → 'DEBUG | debug goes to the file too'
    lines[1]                        # → 'ERROR | calculation failed'
    lines[-1]                       # → 'ZeroDivisionError: division by zero'


# ================================================================
# argparse — command-line arguments
# ================================================================
import argparse

parser = argparse.ArgumentParser(
    prog="resize",
    description="Resize images in a folder.",
)
parser.add_argument("folder", help="folder with images")                  # positional
parser.add_argument("--width", type=int, default=800, help="target width")  # optional, converted to int
parser.add_argument("--format", choices=["png", "jpg"], default="png")    # only these values allowed
parser.add_argument("-v", "--verbose", action="store_true", help="more output")  # flag: True if given
parser.add_argument("--tags", nargs="+", default=[], help="one or more tags")    # list of values

# A real script calls parser.parse_args() with NO arguments (reads sys.argv).
# Here an explicit list is passed so the example runs anywhere.
args = parser.parse_args(["photos", "--width", "1024", "-v", "--tags", "trip", "2024"])
args.folder                         # → 'photos'
args.width                          # → 1024 (int, not '1024')
args.format                         # → 'png' (default)
args.verbose                        # → True
args.tags                           # → ['trip', '2024']
vars(args)                          # → {'folder': 'photos', 'width': 1024, 'format': 'png', 'verbose': True, 'tags': ['trip', '2024']}

defaults = parser.parse_args(["pics"])
(defaults.width, defaults.verbose, defaults.tags)   # → (800, False, [])

# Invalid input: argparse prints an error to stderr and calls sys.exit(2)
try:
    parser.parse_args(["pics", "--format", "gif"])
except SystemExit as e:
    e.code                          # → 2

parser.format_usage().startswith("usage: resize [-h] [--width WIDTH]")   # → True
# "python resize.py -h" prints the full help generated from the help= texts


# ================================================================
# Putting it together: argparse + logging in main()
# ================================================================
import argparse
import logging

def build_parser():
    p = argparse.ArgumentParser(prog="greet")
    p.add_argument("names", nargs="+")
    p.add_argument("--shout", action="store_true")
    p.add_argument("--log-level", default="WARNING",
                   choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return p

def main(argv=None):
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=args.log_level, format="%(levelname)s: %(message)s", force=True)
    log = logging.getLogger("greet")
    log.info("got %d names", len(args.names))
    for name in args.names:
        text = f"hello {name}"
        print(text.upper() if args.shout else text)
    return 0

main(["Ann", "Bob", "--shout", "--log-level", "INFO"])   # → 0
# INFO: got 2 names
# HELLO ANN
# HELLO BOB

# if __name__ == "__main__":
#     sys.exit(main())


# ================================================================
# Cleanup: remove handlers so the file ends with a clean state
# ================================================================
import logging

root = logging.getLogger()
for h in root.handlers[:]:          # copy: we modify the list while looping
    root.removeHandler(h)
    h.close()
logging.shutdown()                  # flush and close everything (also runs at exit)
