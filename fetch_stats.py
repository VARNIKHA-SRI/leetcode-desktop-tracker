"""GitHub Actions helper: save one daily LeetCode snapshot."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from leetcode_api import fetch_stats
from config import LEETCODE_USERNAME

data_dir = Path("data")
data_dir.mkdir(exist_ok=True)
stats = fetch_stats(LEETCODE_USERNAME)
stats["snapshot_date"] = datetime.now(timezone.utc).date().isoformat()

history_path = data_dir / "history.json"
if history_path.exists():
    try:
        history = json.loads(history_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        history = []
else:
    history = []

# Keep one record per UTC date; replace today's record on reruns.
history = [item for item in history if item.get("snapshot_date") != stats["snapshot_date"]]
history.append({
    "snapshot_date": stats["snapshot_date"],
    "total_solved": stats["total_solved"],
    "easy": stats["easy"],
    "medium": stats["medium"],
    "hard": stats["hard"],
    "streak": stats["streak"],
    "active_days": stats["active_days"],
    "acceptance_rate": stats["acceptance_rate"]
})
history.sort(key=lambda item: item["snapshot_date"])
history_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
(data_dir / "latest.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
print(f"Saved LeetCode snapshot for {stats['snapshot_date']}: {stats['total_solved']} solved")
