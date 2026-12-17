"""Reproduce the Journal TLC checks and the matching production journeys."""
import functools
import hashlib
import http.server
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading

TLC_URL = "https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar"
TLC_SHA256 = "936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88"
VERSION = "TLC2 Version 2.19 of 08 August 2024 (rev: 5a47802)"
MODELS = Path("specs/models")

# @spec JRN-004 JRN-005 JRN-007 JRN-008 WRITING-002 WRITING-003
# The expected shortest paths are independent of TLC output. Each real
# property also names its fault switch and its matching Not... witness.
BUILD = "SelectPublic Generate"
TWICE = "Open Back Receive Restore Forward Back Receive Restore"
RULES = {
    "JournalSearch": {
        "CurrentQuery": "TypeQuery TypeQuery Receive",
        "Cleared": "TypeQuery Clear Receive",
        "MetadataFallback": "TypeQuery TypeQuery Fail",
        "RetryResult": "TypeQuery Fail Retry TypeQuery Receive",
    },
    "JournalHistory": {
        "RestoreResult": TWICE,
        "RespectFocus": "Open Back Move Receive Restore",
        "CancelEdit": "Open Back Edit Receive Restore Forward Back Receive Restore",
        "FreshReload": "Open Back Receive Restore Forward Back Reload",
    },
    "JournalPublication": {
        "PublicPages": BUILD,
        "SearchDirectory": BUILD,
        "ArticleBodies": BUILD,
        "PublishedFeed": BUILD,
        "SiteMap": BUILD,
        "RelatedLinks": BUILD,
        "UniqueCanonicals": BUILD,
        "WorkToCareer": BUILD + " Follow",
    },
}
FAULT_PATHS = {
    "CancelEdit": "Open Back Edit",
    "FreshReload": "Open Back Reload",
    "WorkToCareer": BUILD + " Follow Follow",
}
EXTRA_WITNESSES = {
    "JournalSearch": {"Terminal": "TypeQuery Receive Close"},
    "JournalHistory": {"Terminal": TWICE + " Leave"},
    "JournalPublication": {"WorkSlash": BUILD + " Follow"},
}
# Generated and distinct states. Review the bounds before accepting drift.
COUNTS = {"JournalSearch": (281, 110), "JournalHistory": (91, 42), "JournalPublication": (160, 128)}


def verify_config(cfg, rules):
    settings = 'INIT Init\nNEXT Next\nCONSTANT Fault = "none"\n'
    if not rules or cfg != settings + "".join(f"INVARIANT {rule}\n" for rule in rules):
        raise ValueError("Unexpected TLC settings or missing, extra or duplicate invariants")
    return settings


def validate(code, output, *, counts=None, violation=None, path=None):
    stats = re.findall(r"^(\d+) states generated, (\d+) distinct states found, (\d+) states left on queue\.$",
                       output, re.M)
    if len(stats) != 1 or not re.search(r"^Finished in .+ at \(.+\)\s*\Z", output, re.M):
        raise ValueError("Missing, duplicate or truncated TLC summary")
    generated, distinct, queued = map(int, stats[0])
    errors = re.findall(r"^(?:Error|Warning|Fatal error):.*$", output, re.M)
    success = output.count("Model checking completed. No error has been found.")
    if not violation:
        if (code or errors or success != 1 or queued != 0 or not distinct
                or (generated, distinct) != counts or "State 1:" in output):
            raise ValueError("Baseline failed or incomplete exploration")
    else:
        if (code != 12 or success or not distinct or errors != [
                f"Error: Invariant {violation} is violated.", "Error: The behavior up to this point is:"]):
            raise ValueError(f"Expected only the {violation} violation")
        states = re.split(r"^State ", output, flags=re.M)[1:]
        expected = ["Initial predicate", *path.split()]
        if len(states) != len(expected) or len(states) < 2:
            raise ValueError("Missing or unexpected trace states")
        previous = None
        for i, (state, action) in enumerate(zip(states, expected), 1):
            header, _, values = state.partition("\n")
            if not re.fullmatch(fr"{i}: <{action}(?: line \d+,[^>]+)?>", header):
                raise ValueError(f"Expected {action} in trace state {i}")
            fields = re.findall(r"^/\\ (\w+) = .+$", values, re.M)
            if not fields or (i > 1 and fields != previous):
                raise ValueError(f"Incomplete trace state {i}")
            previous = fields
        # Both Work traces have the same action names. Check the chosen
        # alias too, so two copies of the same witness cannot pass.
        aliases = {"NotWorkToCareer": "/work", "NotWorkSlash": "/work/"}
        if violation in aliases and f'legacy = "{aliases[violation]}"' not in values:
            raise ValueError("Missing Work alias in trace")
    return {"generated": generated, "distinct": distinct, "queued": queued}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checker(jar):
    if os.getenv("TLA2TOOLS"):
        shutil.copyfile(os.environ["TLA2TOOLS"], jar)
    else:
        subprocess.run(["curl", "-fsSL", "--retry", "3", TLC_URL, "-o", jar], check=True)
    if digest(jar.read_bytes()) != TLC_SHA256:
        raise ValueError("TLC jar SHA-256 mismatch")


def check(report, jar, model, kind, cfg, *, violation=None, path=None):
    run = {"model": model, "kind": kind, "config": cfg, "config_sha256": digest(cfg.encode()),
           "expected_violation": violation, "expected_path": path, "outcome": "failed"}
    report["runs"].append(run)
    with tempfile.TemporaryDirectory() as tmp:
        source = MODELS / f"{model}.tla"
        shutil.copyfile(source, Path(tmp, source.name))
        Path(tmp, "run.cfg").write_bytes(cfg.encode())
        result = subprocess.run(["java", "-XX:+UseParallelGC", "-Xmx512m", "-Djava.io.tmpdir=.",
                                 "-cp", jar, "tlc2.TLC", "-workers", "1", "-fp", "0",
                                 "-config", "run.cfg", source.name], cwd=tmp, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90)
    output = result.stdout
    # Retain the full trace and checker summary without JVM host or checkout paths.
    run["exit"] = result.returncode
    run["output"] = "\n".join(line for line in output.splitlines()
                             if not line.startswith(("Parsing file ", "Running breadth-first search ")))
    run["output"] = run["output"].replace(tmp, "<scratch>")
    try:
        if not output.startswith(VERSION + "\n"):
            raise ValueError("Unexpected checker version")
        run["states"] = validate(result.returncode, output, counts=COUNTS[model], violation=violation, path=path)
    except ValueError:
        print(output, file=sys.stderr)
        raise
    run["outcome"] = "expected violation" if violation else "passed"
    print(model, kind, violation or "all invariants and deadlocks", run["states"], flush=True)


def formal(report, jar):
    settings = {}
    configs = {}
    for model, rules in RULES.items():
        cfg = (MODELS / f"{model}.cfg").read_bytes()
        source = (MODELS / f"{model}.tla").read_bytes()
        report["models"][model] = {
            "model_sha256": digest(source), "config_sha256": digest(cfg),
            "properties": list(rules),
            "assumptions": " ".join(line[3:] for line in source.decode().splitlines()
                                    if line.startswith("\\* ") and "@spec" not in line),
        }
        configs[model] = cfg.decode()
        settings[model] = verify_config(configs[model], rules)

    for model, rules in RULES.items():
        for rule, path in rules.items():
            cfg = settings[model].replace('"none"', f'"{rule}"') + f"INVARIANT {rule}\n"
            check(report, jar, model, "fault", cfg, violation=rule, path=FAULT_PATHS.get(rule, path))
    for model, rules in RULES.items():
        for rule, path in (rules | EXTRA_WITNESSES[model]).items():
            cfg = settings[model] + f"INVARIANT Not{rule}\n"
            check(report, jar, model, "witness", cfg, violation="Not" + rule, path=path)
    for model in RULES:
        check(report, jar, model, "baseline", configs[model])


class StaticSite(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def runtime(report):
    def run(label, *args):
        report["runtime"][label] = "failed"
        subprocess.run(args, check=True)
        report["runtime"][label] = "passed"

    run("production build", "pnpm", "build")
    run("Journal Node tests", "node", "--test", *sorted(Path("tests").glob("journal-*.test.mjs")))
    run("routes", sys.executable, "tests/journal-routes.py", "-v")
    run("draft builds", sys.executable, "tests/journal-drafts.py", "-v")
    browser = os.getenv("WORKFLOW_BROWSER_PYTHON", sys.executable)
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(StaticSite, directory="dist")) as site:
        url = f"http://127.0.0.1:{site.server_port}"
        os.environ["JOURNAL_URL"] = url
        threading.Thread(target=site.serve_forever, daemon=True).start()
        try:
            run("search, traversal and Work", browser, "tests/journal-shell.py",
                "Search", "Integration.test_work_redirect_and_metadata", "-v")
            run("archive", browser, "tests/journal-writing.browser.py", url, "-v")
        finally:
            site.shutdown()


def revision():
    if subprocess.check_output(["git", "status", "--porcelain"]):
        raise ValueError("Commit the changes before collecting revision-specific evidence")
    return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()


def main():
    sha = revision()
    ci = os.getenv("GITHUB_ACTIONS") == "true"
    origin = "ci" if ci else "local"
    target = Path("journal-evidence", f"{origin}-{sha}.json")
    target.parent.mkdir(exist_ok=True)
    report = {
        "origin": origin, "tested_sha": sha, "event_sha": os.getenv("GITHUB_SHA") if ci else None,
        "run_id": os.getenv("GITHUB_RUN_ID") if ci else None,
        "checker": {"version": VERSION, "url": TLC_URL, "sha256": TLC_SHA256, "deadlock_check": True},
        "models": {}, "runs": [], "runtime": {}, "outcome": "failed",
    }
    try:
        if ci and sha != os.environ["JOURNAL_TEST_SHA"]:
            raise ValueError("The checkout differs from the requested Actions revision")
        subprocess.run([sys.executable, "-B", "tests/formal/test_verify.py", "-v"], check=True)
        with tempfile.TemporaryDirectory() as tmp:
            jar = Path(tmp, "tla2tools.jar")
            checker(jar)
            formal(report, jar)
        runtime(report)
        if sha != revision():
            raise ValueError("Checkout changed during verification")
        report["outcome"] = "passed"
    finally:
        target.write_text(json.dumps(report, indent=2) + "\n")
        print(target, report["outcome"])


if __name__ == "__main__":
    main()
