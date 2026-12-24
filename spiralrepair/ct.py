"""CT chunks of one zarr level (uint8), from a folder or streamed over HTTP.

A scan of the open-data bucket is read from the team's compressed copy when there is one and villa's vc_reader can be
imported: the voxels are the same, the download is 2 to 3 times smaller."""

import json
import os
import re
import sys
import threading
import time
import numpy as np


class Web:
    """GET over connections that stay open (a new connection per chunk is several times slower)"""

    def __init__(s, connections=48):
        import urllib3

        s.pool = urllib3.PoolManager(
            maxsize=connections, block=True, timeout=urllib3.Timeout(connect=15, read=60), retries=False
        )

    def get(s, url, part=None):
        for i in range(8):
            try:
                r = s.pool.request("GET", url, headers={"Range": f"bytes={part}"} if part else None)
                if r.status == 404:
                    return None
                if r.status in (200, 206):
                    return r.data
            except Exception:
                pass
            time.sleep(0.5 + i)
        raise RuntimeError(f"no answer from {url}")


class Packed:
    """compressed copy of a scan: zarr v3, files of 256^3 to 1024^3 voxels that hold chunks of 64^3, codec vc-delta3d (lossless)"""

    NONE = 2**64 - 1

    def __init__(s, web, url, decode, n):
        s.web, s.url, s.decode, s.n, s.files, s.lock = (
            web,
            url,
            decode,
            n,
            {},
            threading.Lock(),
        )  # n = chunks along a file

    @classmethod
    def find(cls, web, url, site=None):
        """the compressed copy that belongs to the zarr level `url`, or None"""
        m = re.match(r"(.*)\.zarr/(\d+)$", url)
        if not m:
            return None
        u = f"{m[1]}-fast-q1-c64-v0.3.2.vcd3d.zarr/{m[2]}"
        try:
            if site and site not in sys.path:
                sys.path.insert(0, site)
            from vc_reader.reader import decompress_bytes

            z = json.loads(web.get(u + "/zarr.json"))
            c = z["codecs"][0]["configuration"]
            codec = c["codecs"][-1]
            n = z["chunk_grid"]["configuration"]["chunk_shape"]
            ok = n in ([256] * 3, [512] * 3, [1024] * 3) and c["chunk_shape"] == [64] * 3
            ok &= (
                codec["name"] == "vc-delta3d" and codec["configuration"]["quant"] == 1 and c["index_location"] == "end"
            )
            if not ok:
                return None
            how = {"id": "vc-delta3d", **codec["configuration"]}
            return cls(web, u, lambda b: np.frombuffer(decompress_bytes(b, how, 64**3), np.uint8), n[0] // 64)
        except Exception:
            return None

    def index(s, k):
        with s.lock:
            e = s.files.setdefault(k, [threading.Lock(), 0])
        with e[0]:
            if isinstance(e[1], int):
                b = s.web.get(f"{s.url}/c/{k[0]}/{k[1]}/{k[2]}", f"-{16 * s.n**3 + 4}")
                e[1] = None if b is None else np.frombuffer(b[:-4], "<u8").reshape(s.n, s.n, s.n, 2)
        return e[1]

    def chunk(s, k):
        """chunk of 128^3 = 2 x 2 x 2 chunks of the copy; the two along x lie next to each other in the file"""
        f = tuple(int(v) * 2 // s.n for v in k)
        ix = s.index(f)
        if ix is None:
            return None
        z, y, x = (int(v) * 2 % s.n for v in k)
        o = np.zeros((128, 128, 128), np.uint8)
        some = False
        for i in range(2):
            for j in range(2):
                e = ix[z + i, y + j, x : x + 2]
                g = [q for q in range(2) if e[q, 1] != s.NONE]
                if not g:
                    continue
                a, b = int(e[g[0], 0]), int(e[g[-1], 0]) + int(e[g[-1], 1])
                d = s.web.get(f"{s.url}/c/{f[0]}/{f[1]}/{f[2]}", f"{a}-{b - 1}")
                assert len(d) == b - a
                for q in g:
                    p = int(e[q, 0]) - a
                    v = s.decode(d[p : p + int(e[q, 1])])
                    o[64 * i : 64 * i + 64, 64 * j : 64 * j + 64, 64 * q : 64 * q + 64] = v.reshape(64, 64, 64)
                some = True
        return o if some else None


class CT:
    def __init__(s, url, site=None):
        s.url = str(url).rstrip("/")
        s.web = Web() if s.url.startswith("http") else None
        m = json.loads(s._read(".zarray"))
        assert m["dtype"] in ("|u1", "<u1") and len(set(m["chunks"])) == 1, "expected uint8 with cubic chunks"
        s.shape, s.n, s.sep = m["shape"], m["chunks"][0], m.get("dimension_separator", ".")
        s.codec = None
        if m["compressor"]:
            import numcodecs

            s.codec = numcodecs.get_codec(m["compressor"])
        s.packed = Packed.find(s.web, s.url, site) if s.web and s.n == 128 else None

    def _read(s, name):
        if s.web:
            return s.web.get(f"{s.url}/{name}")
        f = f"{s.url}/{name}"
        return open(f, "rb").read() if os.path.exists(f) else None

    def chunk(s, k):
        """chunk (z, y, x), or None where the scan is empty"""
        if s.packed:
            try:
                return s.packed.chunk(k)
            except Exception as e:
                print(f"compressed copy of the scan left out from here on ({e!r})", flush=True)
                s.packed = None
        b = s._read(s.sep.join(map(str, k)))
        return None if b is None else np.frombuffer(s.codec.decode(b) if s.codec else b, np.uint8).reshape((s.n,) * 3)
