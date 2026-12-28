"""Compare marked Markdown transcripts with captured process results."""
import argparse
import difflib
import json
import re
from pathlib import Path


def parse(text):
    cases = {}
    current = None
    for line, raw in enumerate(text.splitlines(), 1):
        if current is None:
            if raw.startswith("```example "):
                name = raw[11:].strip()
                if not name or name in cases:
                    raise ValueError(f"Invalid or duplicate example at line {line}")
                current = dict(line=line, stdout=[], stderr=[], exit=0)
            continue
        if "command" not in current:
            if not raw.startswith("$ ") or not raw[2:].strip():
                raise ValueError(f"Expected command at line {line}")
            current["command"] = raw[2:]
            stream = "stdout"
        elif raw == "```":
            cases[name] = current
            current = None
        elif raw == "[stderr]" and stream == "stdout":
            stream = "stderr"
        elif re.fullmatch(r"\[exit -?\d+\]", raw):
            current["exit"] = int(raw[6:-1])
            stream = None
        elif stream is None:
            raise ValueError("Exit marker must be last")
        else:
            current[stream].append(raw)
    if current is not None or not cases:
        raise ValueError("Missing examples or unclosed block")
    return cases


def compare(text, captures):
    cases = parse(text)
    if not isinstance(captures, dict) or set(cases) != set(captures):
        raise ValueError("Example IDs must match capture IDs exactly")
    findings = []
    for name, expected in cases.items():
        actual = captures[name]
        if (type(actual["exit"]) != int or actual["command"] != expected["command"]
                or not all(isinstance(actual[k], str) for k in ("stdout", "stderr"))):
            raise ValueError(f"Invalid capture or command mismatch for {name}")
        changes = {}
        for stream in ("stdout", "stderr"):
            lines = actual[stream].splitlines()
            if lines != expected[stream]:
                changes[stream] = list(difflib.unified_diff(expected[stream], lines,
                                                           "documented", "observed", lineterm=""))
        if actual["exit"] != expected["exit"]:
            changes["exit"] = [expected["exit"], actual["exit"]]
        if changes:
            findings.append(dict(id=name, line=expected["line"], changes=changes))
    return dict(checked=len(cases), findings=findings)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("guide", type=Path)
    parser.add_argument("captures", type=Path)
    args = parser.parse_args()
    try:
        report = compare(args.guide.read_text(encoding="utf-8-sig"),
                         json.loads(args.captures.read_text(encoding="utf-8-sig")))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    raise SystemExit(int(bool(report["findings"])))
