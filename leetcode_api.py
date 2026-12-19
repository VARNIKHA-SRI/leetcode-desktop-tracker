"""Small client for LeetCode's public GraphQL profile/calendar data.

LeetCode does not provide a stable, officially supported public API for this.
If its schema or access rules change, this module may need updating.
"""
import json
import urllib.request
import urllib.error
from datetime import datetime

ENDPOINT = "https://leetcode.com/graphql/"
QUERY = """
query userProfileCalendar($username: String!, $year: Int) {
  matchedUser(username: $username) {
    username
    profile { ranking }
    submitStats {
      acSubmissionNum { difficulty count submissions }
      totalSubmissionNum { difficulty count submissions }
    }
    userCalendar(year: $year) {
      streak
      totalActiveDays
      submissionCalendar
    }
  }
}
"""

def fetch_stats(username):
    year = datetime.now().year
    payload = {
        "query": QUERY,
        "variables": {"username": username, "year": year}
    }
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        ENDPOINT,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Referer": "https://leetcode.com/",
            "User-Agent": "Mozilla/5.0 LeetCodeDesktopTracker/1.0"
        },
        method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"LeetCode returned HTTP {exc.code}. Try again later.") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError("Could not reach LeetCode. Check your internet connection.") from exc

    if result.get("errors"):
        message = result["errors"][0].get("message", "Unknown GraphQL error")
        raise RuntimeError(f"LeetCode API error: {message}")

    user = (result.get("data") or {}).get("matchedUser")
    if not user:
        raise RuntimeError(f"LeetCode user '{username}' was not found or profile data is unavailable.")

    submit = user.get("submitStats") or {}
    accepted_rows = submit.get("acSubmissionNum") or []
    total_rows = submit.get("totalSubmissionNum") or []

    def find_count(rows, difficulty):
        for row in rows:
            if row.get("difficulty") == difficulty:
                return int(row.get("count", 0))
        return 0

    easy = find_count(accepted_rows, "Easy")
    medium = find_count(accepted_rows, "Medium")
    hard = find_count(accepted_rows, "Hard")
    accepted_all = find_count(accepted_rows, "All")
    submissions_all = find_count(total_rows, "All")
    total_solved = accepted_all or (easy + medium + hard)
    acceptance = (accepted_all / submissions_all * 100) if submissions_all else 0.0

    calendar = user.get("userCalendar") or {}
    raw_calendar = calendar.get("submissionCalendar") or "{}"
    try:
        calendar_data = json.loads(raw_calendar) if isinstance(raw_calendar, str) else raw_calendar
    except json.JSONDecodeError:
        calendar_data = {}

    return {
        "username": user.get("username", username),
        "easy": easy,
        "medium": medium,
        "hard": hard,
        "total_solved": total_solved,
        "accepted_submissions": accepted_all,
        "total_submissions": submissions_all,
        "acceptance_rate": round(acceptance, 1),
        "ranking": (user.get("profile") or {}).get("ranking", 0),
        "streak": int(calendar.get("streak") or 0),
        "active_days": int(calendar.get("totalActiveDays") or 0),
        "calendar": calendar_data,
        "fetched_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "year": year
    }
