"""CT chunks of one zarr (v2, uint8) level, from a folder or streamed over HTTP."""

import json
import os
import time
import urllib.error
import urllib.request
import numpy as np


def _get(u):
    for i in range(7):
        try:
            return urllib.request.urlopen(
                urllib.request.Request(u, headers={"User-Agent": "python"}), timeout=60
            ).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(1 + 2 * i)
        except Exception:
            time.sleep(1 + 2 * i)
    raise RuntimeError(f"no answer from {u}")


class CT:
    def __init__(s, url):
        s.url, s.web = str(url).rstrip("/"), str(url).startswith("http")
        m = json.loads(s._read(".zarray"))
        assert m["dtype"] in ("|u1", "<u1") and len(set(m["chunks"])) == 1, "expected uint8 with cubic chunks"
        s.shape, s.n, s.sep = m["shape"], m["chunks"][0], m.get("dimension_separator", ".")
        s.codec = None
        if m["compressor"]:
            import numcodecs

            s.codec = numcodecs.get_codec(m["compressor"])

    def _read(s, name):
        if s.web:
            return _get(f"{s.url}/{name}")
        f = f"{s.url}/{name}"
        return open(f, "rb").read() if os.path.exists(f) else None

    def chunk(s, k):
        """chunk (z, y, x), or None where the scan is empty"""
        b = s._read(s.sep.join(map(str, k)))
        return None if b is None else np.frombuffer(s.codec.decode(b) if s.codec else b, np.uint8).reshape((s.n,) * 3)
