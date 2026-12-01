#!/usr/bin/env python3
"""This repository is public. Fail when a tracked file looks like it holds something that must stay private.

Generic patterns only, so the check itself names no customer, person or host:
- e-mail addresses;
- paths of one person's machine (home folders, synced cloud folders);
- strings that look like secrets: API keys with a known prefix, bearer tokens, long random strings;
- hosts other than the two public MCP addresses: any herokuapp.com address, any other subdomain of the 9TEAMS
  domains, and raw IP addresses.

A line may opt out with the marker `public-check: ok` when the hit is deliberate and harmless.
Exit 0 when clean, 1 when there are hits (each printed as path:line).
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SELF = os.path.relpath(os.path.abspath(__file__), ROOT).replace(os.sep, "/")
MARKER = "public-check: ok"
ALLOWED_HOSTS = {"mcp.9teams.com", "mcp.betateams.com", "9teams.com", "www.9teams.com"}

PATTERNS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "e-mail address"),
    (re.compile(r"/Users/[^<\s/]|/home/[^<\s/]|[A-Za-z]:\\\\?Users\\\\?[^<\s\\]", re.I), "personal home path"),
    (re.compile(r"dropbox|onedrive|cloudstorage|icloud", re.I), "synced cloud folder"),
    (re.compile(r"\b(nt|sk|pk|rk|ghp|gho|ghs|github_pat|xox[abp])_[A-Za-z0-9_]{8,}"), "key-like string"),
    (re.compile(r"Bearer\s+(?!<|\$\{)[A-Za-z0-9._~+/-]{12,}"), "bearer token"),
    (re.compile(r"(?<![\w/.-])[A-Za-z0-9+/_-]{40,}={0,2}(?![\w/.-])"), "long random string"),
    (re.compile(r"\b\d{1,3}(\.\d{1,3}){3}\b"), "IP address"),
    (re.compile(r"[\w.-]+\.herokuapp\.com", re.I), "Heroku host"),
]
HOST = re.compile(r"\b((?:[\w-]+\.)*(?:9teams|betateams)\.com)\b", re.I)


def main():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8").stdout.splitlines()
    hits = 0
    for rel in files:
        if not rel or rel == SELF:
            continue
        try:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                text = fh.read()
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if MARKER in line:
                continue
            found = [what for rx, what in PATTERNS if rx.search(line)]
            found += [f"host {h}" for h in HOST.findall(line) if h.lower() not in ALLOWED_HOSTS]
            if found:
                print(f"FAIL {rel}:{n}: {', '.join(found)}: {line.strip()[:140]}")
                hits += 1
    print("OK nothing private found" if not hits else f"{hits} line(s) to look at")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
