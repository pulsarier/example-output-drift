"""Exercise only the six fixed sample commands and the repaired selector."""
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent / "examples"


def capture(project, *args, stdin=None):
    process = subprocess.run([sys.executable, *args], cwd=root / project, input=stdin,
                             text=True, capture_output=True, timeout=5, check=False)
    return dict(command="python " + " ".join(args), stdout=process.stdout,
                stderr=process.stderr, exit=process.returncode)


def run():
    show = capture("parcel", "parcel.py", "show")
    if show["exit"]:
        raise RuntimeError("Parcel producer failed")
    def pick(key):
        result = capture("parcel", "pick.py", key, stdin=show["stdout"])
        result["command"] = show["command"] + " | " + result["command"]
        return result
    parcel = dict(show=show, pick=pick("id"), status=capture("parcel", "parcel.py", "status"))
    count = dict(total=capture("count", "count.py", "--total"),
                 legacy=capture("count", "count.py", "--legacy"),
                 plain=capture("count", "count.py"))
    return dict(parcel=parcel, count=count), pick("tracking_id")


if __name__ == "__main__":
    reports, repaired = run()
    print(json.dumps(dict(captures=reports, repaired_selector=repaired), indent=2))
