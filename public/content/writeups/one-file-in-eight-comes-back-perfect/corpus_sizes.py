"""File sizes for GovDocs1 archives, read from each ZIP's central directory only.

Range requests fetch the directory at the end of each archive, never the documents.
"""
import concurrent.futures as cf
import io
import json
import sys
import time
import urllib.request
import zipfile

BASE = "https://downloads.digitalcorpora.org/corpora/files/govdocs1/zipfiles/%03d.zip"
UA = {"User-Agent": "research-reader/1.0"}


class RangeFile(io.RawIOBase):
    """Seekable read-only view of a URL. Reads the tail once, then ranges on demand."""

    def __init__(self, url, tail=256 * 1024):
        req = urllib.request.Request(url, headers={**UA, "Range": f"bytes=-{tail}"})
        with urllib.request.urlopen(req, timeout=20) as r:
            if r.status != 206:
                raise RuntimeError(f"no range support: {r.status}")
            self.url = r.url
            self.buf = r.read()
            self.size = int(r.headers["Content-Range"].split("/")[1])
        self.base = self.size - len(self.buf)
        self.pos = 0
        self.fetched = len(self.buf)

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = {0: 0, 1: self.pos, 2: self.size}[whence] + off
        return self.pos

    def read(self, n=-1):
        end = self.size if n is None or n < 0 else min(self.size, self.pos + n)
        if self.pos >= end:
            return b""
        if self.pos >= self.base:
            out = self.buf[self.pos - self.base:end - self.base]
        else:
            req = urllib.request.Request(self.url, headers={**UA, "Range": f"bytes={self.pos}-{end - 1}"})
            with urllib.request.urlopen(req, timeout=20) as r:
                out = r.read()
            self.fetched += len(out)
        self.pos = end
        return out


def listing(n):
    f = RangeFile(BASE % n)
    with zipfile.ZipFile(f) as z:
        rows = [(i.filename.rsplit("/", 1)[-1], i.file_size) for i in z.infolist() if not i.is_dir()]
    return n, rows, f.fetched


if __name__ == "__main__":
    want = [int(x) for x in sys.argv[2:]]
    t = time.time()
    got, errors, wire = {}, {}, 0
    with cf.ThreadPoolExecutor(5) as ex:
        futs = {ex.submit(listing, n): n for n in want}
        for f in cf.as_completed(futs):
            try:
                n, rows, b = f.result()
                got[n], wire = rows, wire + b
            except Exception as e:
                errors[futs[f]] = repr(e)
    json.dump({"archives": {str(k): got[k] for k in sorted(got)}, "errors": errors}, open(sys.argv[1], "w"))
    print(f"{len(got)} archives, {sum(map(len, got.values()))} files, {wire/1e6:.1f} MB fetched, "
          f"{time.time()-t:.1f}s, errors: {errors}")
