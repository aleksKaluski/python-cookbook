# ===========================================================
# Making HTTP requests
# ===========================================================

import requests

# GET request
r = requests.get("https://api.github.com")
print(r.status_code)
print(r.json())

# GET with parameters
params = {"q": "python", "sort": "stars"}
r = requests.get("https://api.github.com/search/repositories", params=params)

# POST request
payload = {"username": "alice", "password": "secret"}
r = requests.post("https://example.com/api/login", json=payload)

# Headers
headers = {"Authorization": "Bearer TOKEN"}
r = requests.get("https://api.example.com/data", headers=headers)

# Handling errors
if r.ok:
    print("Success")
else:
    print("Error:", r.status_code)

# example: send a GET request to: and print the value of the "title" field.
r = requests.get("https://jsonplaceholder.typicode.com/todos/1")
print(r.json()["title"])


# ===========================================================
# Robust requests: timeout, raise_for_status, exceptions
# ===========================================================
import requests

try:
    r = requests.get("https://jsonplaceholder.typicode.com/todos/1", timeout=5)
    r.raise_for_status()                   # raises HTTPError for 4xx / 5xx
    print(r.json()["title"])
except requests.exceptions.Timeout:
    print("server too slow")
except requests.exceptions.HTTPError as e:
    print("bad status:", e.response.status_code)
except requests.exceptions.RequestException as e:   # base class of all the above
    print("request failed:", e)
# NOTE: without timeout= a request can hang forever
# timeout=(3, 10) -> 3 s to connect, 10 s to read


# ===========================================================
# Response details: url (after params), headers, text
# ===========================================================
import requests

try:
    r = requests.get(
        "https://httpbin.org/get",
        params={"q": "python cookbook", "page": 2},
        timeout=5,
    )
    print(r.url)            # https://httpbin.org/get?q=python+cookbook&page=2
    print(r.status_code)    # 200
    print(r.headers["Content-Type"])   # application/json (headers are case-insensitive)
    print(r.text[:60])      # raw body as str (r.content -> bytes)
    print(r.elapsed.total_seconds() < 30)   # True (time the request took)
except requests.exceptions.RequestException as e:
    print("request failed:", e)


# ===========================================================
# Session: shared headers + connection reuse
# ===========================================================
import requests

with requests.Session() as s:
    s.headers.update({"User-Agent": "cookbook-demo/1.0", "Accept": "application/json"})
    try:
        r1 = s.get("https://jsonplaceholder.typicode.com/users/1", timeout=5)
        r2 = s.get("https://jsonplaceholder.typicode.com/posts", params={"userId": 1}, timeout=5)
        print(r1.json()["name"], "-", len(r2.json()), "posts")
        r3 = s.post(
            "https://jsonplaceholder.typicode.com/posts",
            json={"title": "hi", "body": "test", "userId": 1},   # json= sets Content-Type
            timeout=5,
        )
        print(r3.status_code)   # 201 (created; this test API does not really save it)
    except requests.exceptions.RequestException as e:
        print("request failed:", e)
# Good for: many requests to the same host (faster, shared cookies/auth)


# ===========================================================
# API keys from environment variables (never hard-code secrets)
# ===========================================================
import os
import requests

api_key = os.environ.get("API_KEY")        # set in the shell: export API_KEY=...
if api_key is None:
    print("API_KEY not set - skipping authenticated request")
else:
    try:
        r = requests.get(
            "https://httpbin.org/bearer",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=5,
        )
        print(r.status_code)
    except requests.exceptions.RequestException as e:
        print("request failed:", e)


# ===========================================================
# Streaming a download to a (temporary) file
# ===========================================================
import tempfile
from pathlib import Path
import requests

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "download.bin"
    try:
        with requests.get("https://httpbin.org/bytes/50000", stream=True, timeout=10) as r:
            r.raise_for_status()
            with open(path, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):   # never loads all into memory
                    f.write(chunk)
        print("downloaded", path.stat().st_size, "bytes")   # downloaded 50000 bytes
    except requests.exceptions.RequestException as e:
        print("download failed:", e)


# ===========================================================
# Automatic retries: HTTPAdapter + urllib3 Retry
# ===========================================================
import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

retry = Retry(
    total=3,                                # max 3 retries
    backoff_factor=0.5,                     # wait 0.5 s, 1 s, 2 s between tries
    status_forcelist=[429, 500, 502, 503, 504],   # retry on these status codes
    allowed_methods=["GET"],                # only retry safe methods
)

with requests.Session() as s:
    s.mount("https://", HTTPAdapter(max_retries=retry))
    try:
        r = s.get("https://jsonplaceholder.typicode.com/todos/2", timeout=5)
        print(r.status_code, r.json()["id"])   # 200 2
    except requests.exceptions.RequestException as e:   # raised after retries run out
        print("gave up:", e)


# ===========================================================
# Standard library fallback: urllib (no pip install needed)
# ===========================================================
import json
import urllib.error
import urllib.parse
import urllib.request

query = urllib.parse.urlencode({"postId": 1})
url = f"https://jsonplaceholder.typicode.com/comments?{query}"
req = urllib.request.Request(url, headers={"User-Agent": "cookbook-demo/1.0"})

try:
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.load(resp)              # parse JSON straight from the response
    print(resp.status, len(data), "comments")   # 200 5 comments
except (urllib.error.URLError, TimeoutError) as e:   # HTTPError is a subclass of URLError
    print("request failed:", e)
