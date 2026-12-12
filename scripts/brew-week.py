#!/usr/bin/env python3
"""Compare official Homebrew definitions with a snapshot at least 168 hours old."""
import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import platform
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV = dict(os.environ, HOMEBREW_NO_AUTO_UPDATE="1", HOMEBREW_NO_INSTALL_CLEANUP="1",
           HOMEBREW_NO_INSTALLED_DEPENDENTS_CHECK="1", HOMEBREW_NO_ASK="1")


def brew(*args):
    return subprocess.check_output(["brew", *args], env=ENV, text=True)


def fetch(url):
    return subprocess.check_output(["/usr/bin/curl", "-fsS", "--max-time", "25",
                                    "--retry", "2", url])


def snapshot(repo):
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)
    until = cutoff.strftime("%Y-%m-%dT%H:%M:%SZ")
    url = f"https://api.github.com/repos/Homebrew/homebrew-{repo}/commits"
    commit = json.loads(fetch(f"{url}?until={until}&per_page=1"))[0]
    stamp = commit["commit"]["committer"]["date"]
    if stamp > until or not re.fullmatch("[a-f0-9]{40}", commit["sha"]):
        raise ValueError("Invalid snapshot")
    print(repo, stamp, commit["sha"], flush=True)
    return commit["sha"]


def manifest(path):
    for line in path.read_text().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r'(brew|cask) "([a-z0-9@.+_-]+)"( if Hardware::CPU.arm[?])?', line)
        if not match:
            raise ValueError(f"Unsupported entry: {line}")
        kind, name, arm = match.groups()
        if arm and platform.machine() != "arm64":
            print("SKIP", name, "Apple Silicon only")
            continue
        yield name, kind


def info(names):
    result = json.loads(brew("info", "--json=v2", *sorted(names)))
    data = {item.get("token") or item["name"]: item for items in result.values() for item in items}
    if set(names) != set(data):
        raise ValueError("Missing or renamed formula/cask")
    return data


def check(item, refs):
    repo = "cask" if "token" in item else "core"
    if item["tap"] != "homebrew/" + repo or item["disabled"] or item["deprecated"]:
        return "unsupported"
    if repo == "cask" and not re.fullmatch("[0-9a-f]{64}", item.get("sha256") or ""):
        return "unverified download"
    path = item["ruby_source_path"]
    try:
        old = fetch(f"https://raw.githubusercontent.com/Homebrew/homebrew-{repo}/{refs[repo]}/{path}")
    except subprocess.CalledProcessError:
        return "history unavailable"
    if hashlib.sha256(old).hexdigest() != item["ruby_source_checksum"]["sha256"]:
        return "changed or new"
    return "match"


def bottle(item):
    # Require a native bottle; do not fall back to an unreviewed source build.
    major = platform.mac_ver()[0].split(".")[0]
    tag = {"14": "sonoma", "15": "sequoia", "26": "tahoe", "27": "golden_gate"}.get(major)
    if platform.machine() == "arm64":
        tag = "arm64_" + str(tag)
    files = item["bottle"].get("stable", {}).get("files", {})
    return any(files.get(key, {}).get("sha256") for key in (tag, "all"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install", nargs="+", metavar="FORMULA")
    args = parser.parse_args()
    entries = dict(pair for file in ["Brewfile", "Brewfile.dev", "Brewfile.apps"]
                   for pair in manifest(ROOT / file))
    targets = args.install or list(entries)
    if args.install and any(entries.get(n) != "brew" for n in targets):
        parser.error("Only listed formulae can be installed")
    refs = {"core": snapshot("core")}
    if not args.install:
        refs["cask"] = snapshot("cask")
    data = info(targets)
    if args.install:
        while True:
            missing = {dep for item in data.values() for dep in item["dependencies"]} - data.keys()
            if not missing:
                break
            data.update(info(missing))
    denied = []
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        results = pool.map(lambda name: check(data[name], refs), data)
        for name, result in zip(data, results):
            item = data[name]
            version = item.get("version") or item["versions"]["stable"]
            if args.install and not bottle(item):
                result += "; no native bottle"
            print(name, version, result, flush=True)
            if result != "match":
                denied.append(name)
    if args.install:
        if denied:
            raise SystemExit("Install held: " + ", ".join(denied))
        current = info(data)
        if any(current[n]["ruby_source_checksum"] != data[n]["ruby_source_checksum"] for n in data):
            raise SystemExit("Metadata changed; retry")
        subprocess.run(["brew", "install", "--formula", "--force-bottle", *targets],
                       env=ENV, check=True)


if __name__ == "__main__":
    main()
