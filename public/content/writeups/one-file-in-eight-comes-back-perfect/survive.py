"""Which bytes of a file survive WhiteArmor-style partial and header-only modes?

Nothing here encrypts, overwrites or deletes anything. It reads a file, works out
which byte ranges the published description says are kept, and builds two copies in
memory:

  joined : the kept fragments back to back, which is how I read the report's
           description of the group's decryptor
  placed : the same fragments at their original offsets with zeros between them,
           which the report does not describe but a better tool could try

Layout source: CloudSEK, "Cracks in the Armor", 17 Dec 2026.
"""
import hashlib

KIB, MIB = 1024, 1024 * 1024


def kept(size, mode, start=MIB):
    """Byte ranges that survive. `start` is where the first per-megabyte block sits."""
    if mode == "full":
        return [(0, size)]
    if mode == "header":
        return [(0, min(size, 4 * KIB))]
    if mode != "partial":
        raise ValueError(mode)
    out = [(0, min(size, 8 * KIB))]
    pos = start
    while pos < size:
        out.append((pos, min(size, pos + 4 * KIB)))
        pos += MIB
    return out


def joined(data, ranges):
    return b"".join(data[a:b] for a, b in ranges)


def placed(data, ranges):
    out = bytearray(len(data))
    for a, b in ranges:
        out[a:b] = data[a:b]
    return bytes(out)


def share(size, mode, start=MIB):
    return sum(b - a for a, b in kept(size, mode, start)) / size if size else 1.0


def whole(data, mode):
    got = joined(data, kept(len(data), mode))
    return hashlib.sha256(got).digest() == hashlib.sha256(data).digest()


if __name__ == "__main__":
    for label, size in [("4 KiB", 4 * KIB), ("8 KiB", 8 * KIB), ("9 KiB", 9 * KIB),
                        ("64 KiB", 64 * KIB), ("1 MiB", MIB), ("10 MiB", 10 * MIB),
                        ("1 GiB", 1024 * MIB)]:
        print(f"{label:>7}  partial {share(size, 'partial'):8.3%}  header {share(size, 'header'):9.4%}")
    data = bytes(range(256)) * 32
    assert whole(data, "partial") and not whole(data + b"x", "partial")
    assert whole(data[:4096], "header") and not whole(data[:4097], "header")
    # The report does not say where in each megabyte the block sits. Compare a block at
    # each 1 MiB mark with one straight after the 8 KiB head: small files are affected.
    for label, size in [("12 KiB", 12 * KIB), ("64 KiB", 64 * KIB), ("1 GiB", 1024 * MIB)]:
        print(f"{label:>7}  at 1 MiB marks {share(size, 'partial'):8.3%}  after head {share(size, 'partial', 8 * KIB):8.3%}")
