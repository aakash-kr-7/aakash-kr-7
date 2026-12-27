"""The real numbers behind the pictures: contributions and streaks.

    python3 tools/count.py --fetch     ask GitHub, and keep what it says in data/

If GitHub doesn't answer, the last numbers stay.
"""
import json, os, sys, urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).parents[1]
YEAR, PRIVATE, KEPT = ROOT / "data/year.json", ROOT / "data/asweare-days.json", ROOT / "data/kept.json"
LOGIN = "aakash-kr-7"
read = lambda p: json.loads(p.read_text())
write = lambda p, d: p.write_text(json.dumps(d, indent=1) + "\n")


def parse_year(got):
    c = got["data"]["user"]["contributionsCollection"]
    days = {d["date"]: d["contributionCount"] for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"]}
    if len(days) < 300:
        raise ValueError(f"only {len(days)} days came back")
    return {"until": max(days), "private_included": c["restrictedContributionsCount"] > 0, "days": {k: v for k, v in sorted(days.items()) if v}}


def fetch_year():
    q = "query($u:String!){user(login:$u){contributionsCollection{restrictedContributionsCount contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": LOGIN}}).encode(),
                               {"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    return parse_year(json.load(urllib.request.urlopen(r, timeout=30)))


def all_days(data):
    """Asweare's repo is private, so its days come from a file until GitHub counts them itself (Settings, Private
    contributions), and never from both."""
    days = dict(data["days"])
    if not data["private_included"]:
        first = (date.fromisoformat(data["until"]) - timedelta(days=365)).isoformat()
        for d, v in read(PRIVATE)["days"].items():
            if d >= first:
                days[d] = days.get(d, 0) + v
    return days


def streaks(data):
    """(longest, current) runs of days in a row, as (days, first, last). Today can still be empty."""
    days = sorted(date.fromisoformat(d) for d, v in all_days(data).items() if v)
    runs, until = [], date.fromisoformat(data["until"])
    for d in days:
        if runs and d - runs[-1][2] == timedelta(days=1):
            runs[-1] = (runs[-1][0] + 1, runs[-1][1], d)
        else:
            runs.append((1, d, d))
    longest = max(runs, default=(0, until, until), key=lambda r: r[0])
    current = runs[-1] if runs and until - runs[-1][2] <= timedelta(days=1) else (0, until, until)
    return longest, current


def board():
    """Everything the scoreboard shows. The longest streak ever is kept, even after it's more than a year old."""
    data, kept = read(YEAR), read(KEPT)
    longest, current = streaks(data)
    best = kept["longest"]
    if longest[0] >= best["days"]:
        best = {"days": longest[0], "from": longest[1].isoformat(), "to": longest[2].isoformat()}
        write(KEPT, {**kept, "longest": best})
    return {"contributions": sum(all_days(data).values()), "until": data["until"], "longest": best, "current": current[0],
            "still_going": current[0] == best["days"]}


def main():
    if "--fetch" in sys.argv:
        try:
            write(YEAR, fetch_year())
        except Exception as e:
            print("GitHub: kept the old numbers.", e)
    print(json.dumps(board(), indent=1))


if __name__ == "__main__":
    main()
