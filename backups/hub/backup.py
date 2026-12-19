#!/usr/bin/env python3
"""Back up the crew collab hub repo into Baxters-lab/backups/hub/.

Reads via the GitHub connector read tools only. Never writes to the hub repo.
V: file bytes as returned by get_file_contents at HEAD.
G: recursive directory traversal + per-file fetch; sha256 per file.
theta: refuse (exit nonzero, write nothing as a backup) if HEAD cannot be
read, traversal is incomplete, any file fetch fails, or verification fails.
"""
import base64
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

OWNER = "ApplePiesFromScratch"
REPO = "Ai-Teams-development-space-amd-communication-hub."
GH = "/opt/hatch/bin/github"
BASE = os.path.dirname(os.path.abspath(__file__))
LAST = os.path.join(BASE, "LAST_BACKUP.json")
LOG = os.path.join(BASE, "BACKUP_LOG.md")
TZ = ZoneInfo("Pacific/Auckland")


def now():
    return datetime.now(TZ)


def call_read(name, args):
    p = subprocess.run(
        [GH, "call-read-tool", "--name", name, "--arguments-json", json.dumps(args)],
        capture_output=True, text=True, timeout=120,
    )
    if p.returncode != 0:
        raise RuntimeError(f"{name} exited {p.returncode}: {p.stderr.strip()[:500]}")
    d = json.loads(p.stdout)
    if not d.get("ok"):
        raise RuntimeError(f"{name} not ok: {json.dumps(d)[:500]}")
    return d["result"]["content"]


def get_head():
    content = call_read("list_commits", {"owner": OWNER, "repo": REPO, "perPage": 1})
    commits = json.loads(content[0]["text"])
    if not commits:
        raise RuntimeError("list_commits returned no commits")
    c = commits[0]
    return {
        "sha": c["sha"],
        "message": c["commit"]["message"],
        "author_date": c["commit"]["author"]["date"],
    }


def list_dir(path):
    content = call_read("get_file_contents", {"owner": OWNER, "repo": REPO, "path": path})
    return json.loads(content[0]["text"])


def traverse():
    files = []  # {path, size, git_sha}
    stack = ["/"]
    seen_dirs = set()
    while stack:
        d = stack.pop()
        if d in seen_dirs:
            continue
        seen_dirs.add(d)
        for entry in list_dir(d):
            if entry["type"] == "dir":
                stack.append(entry["path"])
            elif entry["type"] == "file":
                files.append({"path": entry["path"], "size": entry.get("size"),
                              "git_sha": entry.get("sha")})
            else:
                raise RuntimeError(f"unexpected entry type {entry['type']} at {entry['path']}")
    files.sort(key=lambda f: f["path"])
    return files


def fetch_file(path):
    content = call_read("get_file_contents", {"owner": OWNER, "repo": REPO, "path": path})
    for item in content:
        if item.get("type") == "resource":
            res = item["resource"]
            if "text" in res:
                return res["text"].encode("utf-8")
            if "blob" in res:
                return base64.b64decode(res["blob"])
            raise RuntimeError(f"resource without text/blob for {path}: {list(res)}")
    raise RuntimeError(f"no resource content for {path}: {json.dumps(content)[:300]}")


def append_log(line):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def main():
    ts = now()
    ts_str = ts.strftime("%Y-%m-%d %H:%M:%S %Z")
    date_str = ts.strftime("%Y-%m-%d")
    head = get_head()

    last = None
    if os.path.exists(LAST):
        with open(LAST, encoding="utf-8") as f:
            last = json.load(f)

    if last and last.get("head_sha") == head["sha"]:
        append_log(f"- {ts_str}: no-change check, HEAD {head['sha']} unchanged since "
                   f"{last.get('snapshot_date')} backup.")
        print(json.dumps({"status": "no_change", "head_sha": head["sha"]}))
        return 0

    files = traverse()
    if not files:
        raise RuntimeError("traversal found zero files; refusing empty backup")

    snap_dir = os.path.join(BASE, date_str)
    os.makedirs(snap_dir, exist_ok=True)

    manifest_files = []
    for f in files:
        data = fetch_file(f["path"])
        dest = os.path.join(snap_dir, f["path"])
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as out:
            out.write(data)
        manifest_files.append({
            "path": f["path"],
            "sha256": hashlib.sha256(data).hexdigest(),
            "size_bytes": len(data),
            "git_blob_sha": f["git_sha"],
            "github_reported_size": f["size"],
        })

    manifest = {
        "repo": f"{OWNER}/{REPO}",
        "head_sha": head["sha"],
        "head_message": head["message"],
        "head_author_date_utc": head["author_date"],
        "backup_timestamp": ts.isoformat(),
        "backup_timestamp_display": ts_str,
        "snapshot_date": date_str,
        "file_count": len(manifest_files),
        "files": manifest_files,
    }
    manifest_path = os.path.join(snap_dir, "MANIFEST.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")

    # Verify: re-read manifest, check every file (superset of the 3-file
    # spot-check), and report the first 3 as the named spot-check.
    with open(manifest_path, encoding="utf-8") as f:
        reread = json.load(f)
    assert reread["head_sha"] == head["sha"], "manifest HEAD mismatch on re-read"
    checked = []
    for mf in reread["files"]:
        p = os.path.join(snap_dir, mf["path"])
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h != mf["sha256"]:
            raise RuntimeError(f"sha256 mismatch after write: {mf['path']}")
        checked.append(mf["path"])
    spot = checked[:3]

    last_record = {
        "repo": f"{OWNER}/{REPO}",
        "head_sha": head["sha"],
        "head_message": head["message"],
        "snapshot_date": date_str,
        "snapshot_dir": f"backups/hub/{date_str}",
        "file_count": len(manifest_files),
        "backup_timestamp": ts.isoformat(),
        "first_backup": last is None,
        "verified_files": len(checked),
        "spot_check": spot,
    }
    with open(LAST, "w", encoding="utf-8") as f:
        json.dump(last_record, f, indent=2)
        f.write("\n")

    append_log(f"- {ts_str}: backup {date_str}, HEAD {head['sha']}, "
               f"{len(manifest_files)} files, verified {len(checked)} sha256 "
               f"(spot-check: {', '.join(spot)})."
               + (" FIRST BACKUP." if last is None else ""))

    print(json.dumps({"status": "backed_up", "head_sha": head["sha"],
                      "files": len(manifest_files), "verified": len(checked),
                      "spot_check": spot, "snapshot_dir": snap_dir,
                      "first_backup": last is None}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        ts_str = now().strftime("%Y-%m-%d %H:%M:%S %Z")
        append_log(f"- {ts_str}: FAILED: {e}")
        print(json.dumps({"status": "failed", "error": str(e)}), file=sys.stderr)
        sys.exit(1)
