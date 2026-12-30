"""Collect GitHub profile data and reduce it to the numbers the drawings need."""
import json
import urllib.error
import urllib.request

QUERY = """
query($user: String!) {
  user(login: $user) {
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
      totalPullRequestContributions
      totalIssueContributions
      commitContributionsByRepository(maxRepositories: 100) {
        repository { primaryLanguage { name } }
        contributions { totalCount }
      }
    }
    repositories(ownerAffiliations: OWNER, first: 100) { nodes { stargazerCount } }
  }
}
"""


def fetch(user: str, token: str) -> dict:
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"user": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "readme-art"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except (urllib.error.URLError, ValueError) as error:
        raise RuntimeError(f"GitHub request failed: {error}") from error
    user_data = (payload.get("data") or {}).get("user")
    if payload.get("errors") or not user_data:
        raise RuntimeError(f"GitHub returned an error: {payload.get('errors')}")
    return user_data


def _streaks(counts: list) -> tuple:
    longest = run = 0
    for count in counts:
        run = run + 1 if count else 0
        longest = max(longest, run)
    # Today may not have a commit yet, so a trailing zero does not end the streak.
    past = counts[:-1] if counts and not counts[-1] else counts
    current = 0
    for count in reversed(past):
        if not count:
            break
        current += 1
    return longest, current


def summarize(raw: dict) -> dict:
    collection = raw["contributionsCollection"]
    calendar = collection["contributionCalendar"]
    weeks = [[day["contributionCount"] for day in week["contributionDays"]] for week in calendar["weeks"]]
    longest, current = _streaks([count for week in weeks for count in week])

    by_language = {}
    for entry in collection["commitContributionsByRepository"]:
        language = entry["repository"]["primaryLanguage"]
        name = language["name"] if language else None
        by_language[name] = by_language.get(name, 0) + entry["contributions"]["totalCount"]
    named = sorted(((n, c) for n, c in by_language.items() if n and c), key=lambda item: (-item[1], item[0]))
    languages = [[name, count] for name, count in named[:3]]
    rest = sum(by_language.values()) - sum(count for _, count in languages)
    if rest:
        languages.append(["Other", rest])

    totals = [sum(week) for week in weeks][-52:]
    totals = [0] * (52 - len(totals)) + totals
    starts = [week["contributionDays"][0]["date"] for week in calendar["weeks"]][-52:]
    starts = [""] * (52 - len(starts)) + starts
    return {
        "total": sum(totals),
        "weeks": totals,
        "week_starts": starts,
        "longest_streak": longest,
        "current_streak": current,
        "weekly_mean": sum(totals) / 52,
        "stars": sum(repo["stargazerCount"] for repo in raw["repositories"]["nodes"]),
        "prs": collection["totalPullRequestContributions"],
        "issues": collection["totalIssueContributions"],
        "languages": languages,
    }
