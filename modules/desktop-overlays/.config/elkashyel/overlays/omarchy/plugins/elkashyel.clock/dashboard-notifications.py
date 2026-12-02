
import json
import os
from pathlib import Path

state = Path(
    os.environ.get("XDG_STATE_HOME")
    or Path.home() / ".local/state"
)

base = state / "omarchy/notifications"
files = list(base.glob("*.json"))
files += list((base / "history").glob("*.json"))

ranked = []

for file in files:
    try:
        ranked.append((file.stat().st_mtime_ns, file))
    except OSError:
        pass

ranked.sort(key=lambda item: item[0], reverse=True)

rows = []
seen = set()

for _, file in ranked[:20]:
    try:
        data = json.loads(file.read_text())
    except (OSError, ValueError):
        continue

    entries = data if isinstance(data, list) else [data]

    for item in entries:
        if not isinstance(item, dict):
            continue

        app = str(
            item.get("appName")
            or item.get("app_name")
            or item.get("application")
            or "System"
        )

        title = str(
            item.get("summary")
            or item.get("title")
            or ""
        )

        body = str(
            item.get("body")
            or item.get("message")
            or ""
        )

        if not title and not body:
            continue

        key = (app, title, body)

        if key in seen:
            continue

        seen.add(key)

        rows.append({
            "app": app[:80],
            "title": title[:160],
            "body": body[:240]
        })

        if len(rows) >= 3:
            break

    if len(rows) >= 3:
        break

print(json.dumps(rows, ensure_ascii=True))
