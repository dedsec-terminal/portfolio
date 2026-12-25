"""Where do planted markers end up inside an OpenCode data directory?

Point it at a COPY of the data directory; it renames one file inside that copy. Looks at raw file bytes, at
every row of every SQLite table, and inside every object of any git store it finds.
"""
import os
import re
import sqlite3
import subprocess
import sys
from collections import defaultdict

MARK = re.compile(rb"CANARY-([A-Z]+)-[0-9a-f]{4}")


def git_objects(gitdir):
    def run(*args):
        # Fail loudly: a store Git cannot open must not look like a store with no markers.
        # On Windows a long folder path is enough to cause that.
        r = subprocess.run(["git", f"--git-dir={gitdir}", *args], capture_output=True)
        if r.returncode:
            sys.exit(f"git could not read {gitdir}: {r.stderr.decode(errors='replace').strip()}")
        return r.stdout

    for line in run("cat-file", "--batch-all-objects", "--batch-check").splitlines():
        oid, kind, _ = line.split()
        yield kind.decode(), oid.decode(), run("cat-file", kind.decode(), oid.decode())


def main(root):
    seen = defaultdict(lambda: defaultdict(int))
    stores = []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x != "node_modules"]
        if "objects" in dirs and "HEAD" in files:
            stores.append(d)
            dirs.clear()
            continue
        for f in files:
            p = os.path.join(d, f)
            rel = os.path.relpath(p, root).replace("\\", "/")
            for m in MARK.finditer(open(p, "rb").read()):
                seen[m[1].decode()]["raw " + rel] += 1
            if f.endswith(".db"):
                db = sqlite3.connect(f"file:{p.replace(os.sep, '/')}?mode=ro", uri=True)
                for (t,) in db.execute("select name from sqlite_master where type='table'").fetchall():
                    cur = db.execute(f'select * from "{t}"')
                    cols = [c[0] for c in cur.description]
                    for row in cur:
                        for c, v in zip(cols, row):
                            b = v if isinstance(v, bytes) else str(v).encode()
                            for m in MARK.finditer(b):
                                seen[m[1].decode()][f"sql {rel} {t}.{c}"] += 1
                db.close()
    for s in stores:
        # OpenCode points its store at the project's own .git through an alternates
        # file. Objects reached that way were not copied by OpenCode, so drop the link.
        alt = os.path.join(s, "objects", "info", "alternates")
        if os.path.exists(alt):
            print("borrowed object store ignored:", open(alt).read().strip())
            os.replace(alt, alt + ".off")
        kinds = defaultdict(int)
        for kind, oid, body in git_objects(s):
            kinds[kind] += 1
            for m in MARK.finditer(body):
                seen[m[1].decode()][f"git {os.path.relpath(s, root)} {kind} {oid[:10]}".replace("\\", "/")] += 1
        print("git store:", os.path.relpath(s, root).replace("\\", "/"), dict(kinds))
    for k in ("PROMPT", "READ", "SHELL", "WRITE", "DELETED", "UNTRACKED", "COMMITTED", "IGNORED", "BIG"):
        print(f"\n{k}")
        for where, n in sorted(seen[k].items()) or [("nowhere", 0)]:
            print(f"   {n:3} {where}")


if __name__ == "__main__":
    main(sys.argv[1])
