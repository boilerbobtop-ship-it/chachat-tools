"""Offline ChaChat report. Input is a normalized summary, never a server log."""
import argparse
import json
from pathlib import Path

SERVICES = ("matrix", "calls", "backups", "site", "home")
MEDIA = ("audio", "video")


def transitions(samples):
    """Emit one alert per change confirmed by three consecutive samples."""
    incident = False
    streak = 0
    for index, ok in enumerate(samples, 1):
        if ok is None or ok != incident:
            streak = 0
            continue
        streak += 1
        if streak == 3:
            incident = not incident
            streak = 0
            yield {"sample": index, "event": "down" if incident else "recovered"}


def evidence(count):
    if count is None:
        return "unknown"
    if type(count) is not int or count < 0:
        raise ValueError("Expected a non-negative packet delta or null")
    return "observed" if count else "zero"


def report(data):
    if type(data) is not dict or set(data) != {"checks", "calls"}:
        raise ValueError("Expected checks and calls only")
    checks = data["checks"]
    if type(checks) is not dict or set(checks) - set(SERVICES):
        raise ValueError("Unknown service")
    services = {}
    for service, samples in sorted(checks.items()):
        if type(samples) is not list or any(
            x is not None and type(x) is not bool for x in samples
        ):
            raise ValueError("Expected a list of booleans or nulls")
        events = list(transitions(samples))
        services[service] = {
            "last": samples[-1] if samples else None,
            "open": bool(events and events[-1]["event"] == "down"),
            "events": events,
        }
    if type(data["calls"]) is not list:
        raise ValueError("Expected a list of call windows")
    calls = []
    for call in data["calls"]:
        if type(call) is not dict or set(call) != set(MEDIA):
            raise ValueError("Expected audio and video deltas")
        calls.append({key: evidence(call[key]) for key in MEDIA})
    return {"services": services, "calls": calls}


def dashboard(result):
    states = {True: "OK", False: "Failed", None: "Unknown"}
    cards = []
    for name, item in result["services"].items():
        history = " · ".join(f'#{e["sample"]} {e["event"]}' for e in item["events"])
        status = "Open incident" if item["open"] else "No open incident"
        cards.append(f'<article><b>{name}</b><h2>{states[item["last"]]}</h2>'
                     f'{status}<p>{history or "No transitions"}</p></article>')
    rows = "".join(
        f'<tr><td>{i}</td><td>{c["audio"]}</td><td>{c["video"]}</td></tr>'
        for i, c in enumerate(result["calls"], 1)
    )
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ChaChat | Operations</title><style>
body{background:#0c1b29;color:#f2f7ff;font:16px/1.5 system-ui;margin:5% auto;
width:90%;max-width:980px}section{display:grid;gap:14px;
grid-template-columns:repeat(auto-fit,minmax(min(210px,100%),1fr))}
article,table{background:#163045;border-radius:14px;padding:20px;overflow-wrap:anywhere}
b{color:#75edcd;text-transform:uppercase;letter-spacing:.1em}
p{color:#c0d7e7}table{width:100%;text-align:left;padding:8px}td,th{padding:8px}
td{border-top:1px solid #335066}</style><main><b>ChaChat / Offline</b>
<h1>Service checks</h1><p>Latest sample and confirmed incidents · threshold 3</p>
<section>""" + "".join(cards) + """</section><h2>Call windows</h2>
<p>Sender packets only. Zero means no increase. Unknown means no measurement.
Receiver playback is unverified.</p><table><thead><tr><th>#</th><th>Audio</th>
<th>Video</th></tr></thead><tbody>""" + rows + "</tbody></table></main></html>"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--html", type=Path, help="Create a new offline report")
    args = parser.parse_args()
    try:
        result = report(json.loads(args.input.read_text(encoding="utf-8-sig")))
        if args.html:
            with args.html.open("x", encoding="utf-8") as output:
                output.write(dashboard(result))
        else:
            print(json.dumps(result, indent=2))
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
