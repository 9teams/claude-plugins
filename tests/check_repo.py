#!/usr/bin/env python3
"""Repository checks, run by CI on every push and pull request. Standard library only.

1. Each plugin listed in .claude-plugin/marketplace.json exists, has the same name and the same version in its own
   plugins/<name>/.claude-plugin/plugin.json, and that version looks like MAJOR.MINOR.PATCH.
2. A change to any file under a plugin's folder comes with a higher version of that plugin. Without a bump,
   `claude plugin update` keeps the old files on the users' machines, so every change is a release.
   The base is $BASE_SHA when set (CI sets it to the commit before the push, or to the target branch of a pull
   request), otherwise HEAD~1. The check is skipped when that base is not available (first commit, shallow clone).

3. The skill my-work-loop is the same text the 9TEAMS MCP server serves (tool loop_guide). Its hash is pinned
   here and in the server's tests: change the text in both places together.

Exit 0 when everything passes, 1 otherwise.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED = {"plugins/9teams/skills/my-work-loop/SKILL.md": "e596b2e8296ceb25"}
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def as_tuple(version):
    return tuple(int(x) for x in version.split("."))


def version_at(commit, folder):
    code, out = git("show", f"{commit}:{folder}/.claude-plugin/plugin.json")
    if code != 0:
        return None
    try:
        return json.loads(out).get("version")
    except ValueError:
        return None


def main():
    problems = []
    market = load(os.path.join(ROOT, ".claude-plugin", "marketplace.json"))
    folders = {}
    for entry in market.get("plugins", []):
        name = entry.get("name")
        folder = entry.get("source", "").replace("\\", "/").lstrip("./").rstrip("/")
        manifest = os.path.join(ROOT, folder, ".claude-plugin", "plugin.json")
        if not os.path.isfile(manifest):
            problems.append(f"{name}: {folder}/.claude-plugin/plugin.json is missing")
            continue
        own = load(manifest)
        version = own.get("version", "")
        if own.get("name") != name:
            problems.append(f"{name}: plugin.json has name {own.get('name')!r}")
        if not SEMVER.match(version):
            problems.append(f"{name}: version {version!r} is not MAJOR.MINOR.PATCH")
        if entry.get("version") is not None and entry.get("version") != version:
            problems.append(f"{name}: marketplace.json says {entry.get('version')}, plugin.json says {version}")
        folders[folder] = version
    print("plugins: " + ", ".join(f"{f} {v}" for f, v in folders.items()))

    for rel, pinned in SHARED.items():
        with open(os.path.join(ROOT, rel), "rb") as fh:
            found = hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest()[:16]
        if found != pinned:
            problems.append(f"{rel}: hash {found}, pinned {pinned}: copy the text to the MCP server's guide too and "
                            "set the same hash here and in its tests")

    base = os.environ.get("BASE_SHA", "").strip()
    if not base or set(base) == {"0"}:
        base = "HEAD~1"
    if git("cat-file", "-e", base + "^{commit}")[0] != 0:
        print(f"version bump check skipped: base {base} is not available")
    else:
        _, out = git("diff", "--name-only", base, "HEAD")
        changed = [c for c in out.splitlines() if c]
        for folder, now in folders.items():
            touched = [c for c in changed if c.startswith(folder + "/")]
            if not touched:
                continue
            before = version_at(base, folder)
            if before is None:
                print(f"{folder}: new since {base[:12]}, version {now}")
            elif not SEMVER.match(before or "") or not SEMVER.match(now):
                problems.append(f"{folder}: cannot compare versions {before!r} and {now!r}")
            elif as_tuple(now) <= as_tuple(before):
                problems.append(f"{folder}: {len(touched)} file(s) changed since {base[:12]} but the version is "
                                f"{now} (was {before}); raise it in plugin.json and marketplace.json")
            else:
                print(f"{folder}: {len(touched)} file(s) changed, version {before} -> {now}")

    for p in problems:
        print("FAIL " + p)
    print("OK repo checks" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
