"""Read-only HTTPS acquisition. Never extract or execute a remote program."""
from __future__ import annotations

import hashlib
import io
import time
import urllib.error
import urllib.request
from pathlib import Path
from zipfile import ZipFile

FIGSHARE = "https://ndownloader.figshare.com/files/36862509"
TOTAL = 600_578_333
ONS = ("https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
       "ear_subsistema_di/EAR_DIARIO_SUBSISTEMA_{}.csv")
RIBEIRO = ("https://raw.githubusercontent.com/tatianefribeiro/ubxiiarma/main/"
           "EAR_southeast_may01-2000_aug31-2019.csv")


def request(url, limit, section=None):
    headers = {"Accept-Encoding": "identity"}
    if section is not None:
        headers["Range"] = f"bytes={section[0]}-{section[1]}"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=45) as response:
                if response.url.split(":", 1)[0] != "https":
                    raise ValueError("HTTPS required")
                if section is not None:
                    expected = f"bytes {section[0]}-{section[1]}/{TOTAL}"
                    if response.status != 206 or response.headers.get("Content-Range") != expected:
                        raise ValueError(f"Figshare did not honor the byte range {expected}")
                elif response.status != 200:
                    raise ValueError(f"Unexpected HTTP {response.status}")
                data = response.read(limit + 1)
                if len(data) > limit or (section is not None and len(data) != limit):
                    raise ValueError(f"Unexpected length for {url}")
                return data
        except (OSError, ValueError) as exc:
            if attempt == 2:
                raise RuntimeError(f"Unable to download {url}: {exc}") from exc
            time.sleep(attempt + 1)


class FigshareZip(io.RawIOBase):
    """A seekable facade for Table.zip. Keep request count small by caching blocks."""

    def __init__(self):
        super().__init__()
        self.pos = 0
        self.blocks = []

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = [0, self.pos, TOTAL][whence] + offset
        return self.pos

    def seekable(self):
        return True

    def read(self, size=-1):
        start = self.pos
        end = TOTAL if size < 0 else min(start + size, TOTAL)
        if start < 0 or end - start > 2_000_000:
            raise ValueError("Unexpected request for Figshare v1")
        if end <= start:
            return b""
        for base, data in self.blocks:
            if base <= start and end <= base + len(data):
                self.pos = end
                return data[start - base:end - base]
        base = min(start, TOTAL - 262_144)
        stop = min(TOTAL, max(end, base + 262_144))
        # The query distinguishes byte ranges at HTTP caches.
        url = f"{FIGSHARE}?range_start={base}&range_end={stop}"
        data = request(url, stop - base, (base, stop - 1))
        self.blocks.append((base, data))
        self.pos = end
        return data[start - base:end - base]


def members(raw, table_names):
    """Fetch only selected CSV/RDS members. SHA checks precede parsing and writes."""
    if not table_names:
        return
    local = Path(raw) / "Table.zip"
    stream = local.open("rb") if local.exists() else FigshareZip()
    with stream, ZipFile(stream) as z:
        for name, expected in table_names.items():
            entry = z.getinfo(name)
            if entry.file_size > 1_000_000 or entry.compress_size > 1_000_000:
                raise ValueError(f"Unexpected member size for {name}")
            data = z.read(entry)
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError(f"SHA-256 mismatch: {name}")
            yield Path(name).name, data
