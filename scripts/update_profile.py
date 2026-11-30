# -*- coding: utf-8 -*-
"""Fetch GitHub data and refresh the generated profile visuals."""
import json
import os
import urllib.request
from datetime import datetime, timezone

from profile_visuals import (render_activity, render_changelog, render_languages,
                             render_stats, render_streak, render_topology)

LOGIN = "Abdosrad07"
API = "https://api.github.com"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "generated")

MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
          "juil.", "août", "sept.", "oct.", "nov.", "déc."]

DESC_MAP = {
    "SupOneAI": "Assistant RAG pour SUP'PTIC · Gemini + FAISS",
    "SIGIS": "Gestion de la scolarité · client-serveur",
    "pyrolens": "MODIS/VIIRS harmonisés · NASA Space Apps 2026",
    "voiceops": "Copilote vocal de troubleshooting réseau",
    "POSTrack": "Suivi Partenaire → DSM → BTS → POS",
    "pimarket": "Marketplace Pi Network · escrow",
    "projet-collectif": "FarmNavigator · NASA Space Apps 2025",
    "NetLabOps": "Laboratoire NetDevOps",
    "Systems-and-Networks-Security": "Rapports de sécurité réseaux",
    "surveillance-acoustique-arduino": "Station acoustique Arduino",
    "embedded-network-supervision": "Supervision UART Arduino / Python",
    "Offloria": "Serveur de contenus éducatifs hors ligne",
}


def api(path):
    req = urllib.request.Request(API + path)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", LOGIN + "-profile-visuals")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def french_date(value):
    dt = datetime.strptime(value[:10], "%Y-%m-%d")
    return f"{dt.day} {MONTHS[dt.month - 1]} {dt.year}"


def short_date(value):
    dt = datetime.strptime(value[:10], "%Y-%m-%d")
    return f"{dt.day} {MONTHS[dt.month - 1]}"


def graphql(query):
    req = urllib.request.Request(API + "/graphql", data=json.dumps({"query": query}).encode())
    req.add_header("Content-Type", "application/json")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)["data"]


CALENDAR_QUERY = """
query { user(login: "%s") { contributionsCollection {
  contributionCalendar { totalContributions
    weeks { contributionDays { date contributionCount } } } } } }
""" % LOGIN


def streak_data(days):
    counts = [(d["date"], d["contributionCount"]) for d in days]
    active = sum(1 for _, c in counts if c > 0)

    best, best_range = 0, "—"
    run, start = 0, None
    for date, count in counts:
        if count > 0:
            run += 1
            start = start or date
            if run > best:
                best, best_range = run, f"{short_date(start)} → {short_date(date)}"
        else:
            run, start = 0, None

    end = len(counts) - 1
    if end >= 0 and counts[end][1] == 0:
        end -= 1
    i, current = end, 0
    while i >= 0 and counts[i][1] > 0:
        current += 1
        i -= 1
    current_range = (f"{short_date(counts[i + 1][0])} → {short_date(counts[end][0])}"
                     if current else "AUCUNE SÉRIE EN COURS")

    return {"current": current, "current_range": current_range,
            "best": best, "best_range": best_range, "active_days": active}


def main():
    user = api(f"/users/{LOGIN}")
    repos = [r for r in api(f"/users/{LOGIN}/repos?per_page=100&sort=pushed")
             if not r["fork"] and r["size"] > 0 and r["name"] != LOGIN]

    langs = {}
    for repo in repos:
        for name, size in api(f"/repos/{LOGIN}/{repo['name']}/languages").items():
            langs[name] = langs.get(name, 0) + size
    total = sum(langs.values()) or 1
    ranked = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)
    percentages = [(name, round(100 * size / total, 1)) for name, size in ranked]

    commits = api(f"/search/commits?q=author:{LOGIN}&per_page=1")["total_count"]

    recent = sorted(repos, key=lambda r: r["pushed_at"], reverse=True)[:5]
    items = [{
        "name": r["name"],
        "date": french_date(r["pushed_at"]),
        "desc": DESC_MAP.get(r["name"]) or (r.get("description") or "—"),
    } for r in recent]

    stats = {
        "repos": user["public_repos"],
        "commits": commits,
        "stars": sum(r["stargazers_count"] for r in repos),
        "followers": user["followers"],
        "updated": datetime.now(timezone.utc).strftime("%d/%m/%Y"),
    }

    streak = None
    try:
        calendar = graphql(CALENDAR_QUERY)["user"]["contributionsCollection"]["contributionCalendar"]
        days = [d for w in calendar["weeks"] for d in w["contributionDays"]]
        streak = streak_data(days)
        streak["total"] = calendar["totalContributions"]
    except Exception as exc:
        days = None
        print("streak: graphql unavailable, keeping previous card —", exc)

    os.makedirs(OUT, exist_ok=True)
    for theme in ("dark", "light"):
        suffix = "" if theme == "dark" else "-light"
        files = {
            f"stats{suffix}.svg": render_stats(stats, theme),
            f"languages{suffix}.svg": render_languages(percentages, theme),
            f"changelog{suffix}.svg": render_changelog(items, theme),
            f"topology{suffix}.svg": render_topology(theme),
        }
        if streak:
            files[f"streak{suffix}.svg"] = render_streak(streak, theme)
            files[f"activity{suffix}.svg"] = render_activity(days, streak["total"], theme)
        for name, content in files.items():
            with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
                f.write(content)
            print("wrote", name)


if __name__ == "__main__":
    main()
