"""
NBA Standings — full parser with all 23 ESPN stats per team.
Serves conference + league standings with playoff zone classification.
"""

from scraper import get_standings

# Playoff zone thresholds (per conference, 15 teams each)
PLAYOFF_SEEDS   = 6   # Top 6 → direct playoff
PLAYIN_SEEDS    = 10  # 7-10  → play-in tournament
# 11-15 → lottery


def _clincher_label(code: str) -> str | None:
    mapping = {"x": "CLINCHED", "y": "DIV", "e": "ELIMINATED", "z": "CONF"}
    return mapping.get(str(code).lower().strip()) if code else None


def _streak_info(display: str):
    """'W3' → { type: 'W', count: 3 }"""
    if not display or display == "N/A":
        return {"type": "-", "count": 0, "display": "-"}
    d = str(display).strip()
    t = d[0] if d and d[0] in ("W", "L") else "-"
    try:
        count = int(d[1:])
    except Exception:
        count = 0
    return {"type": t, "count": count, "display": d}


def _zone(seed: int) -> str:
    if seed <= PLAYOFF_SEEDS:
        return "playoff"
    if seed <= PLAYIN_SEEDS:
        return "playin"
    return "lottery"


def parse_full_standings(raw: dict) -> dict:
    conferences = []

    for conf in raw.get("children", []):
        conf_name  = conf.get("name", "")
        conf_abbr  = conf.get("abbreviation", "")
        entries    = conf.get("standings", {}).get("entries", [])

        teams = []
        for entry in entries:
            team_raw = entry.get("team", {})
            logos    = team_raw.get("logos", [])
            logo     = logos[0].get("href", "") if logos else ""

            # Build stat map by name
            stats_list = entry.get("stats", [])
            sv  = {s["name"]: s.get("value")        for s in stats_list}   # numeric
            sd  = {s["name"]: s.get("displayValue")  for s in stats_list}  # display strings

            wins      = int(sv.get("wins", 0) or 0)
            losses    = int(sv.get("losses", 0) or 0)
            win_pct   = float(sv.get("winPercent", 0) or 0)
            seed      = int(sv.get("playoffSeed", 99) or 99)
            gb_raw    = sd.get("gamesBehind", "-")
            gb        = gb_raw if gb_raw else "-"
            ppg       = round(float(sv.get("avgPointsFor",     0) or 0), 1)
            oppg      = round(float(sv.get("avgPointsAgainst", 0) or 0), 1)
            diff      = round(float(sv.get("differential",     0) or 0), 1)

            home_rec  = sd.get("Home",             "N/A")
            road_rec  = sd.get("Road",             "N/A")
            vs_div    = sd.get("vs. Div.",         "N/A")
            vs_conf   = sd.get("vs. Conf.",        "N/A")
            last_ten  = sd.get("Last Ten Games",   "N/A")
            streak_d  = sd.get("streak",           "-")
            clincher  = _clincher_label(sd.get("clincher", ""))
            overall   = sd.get("overall",          f"{wins}-{losses}")

            teams.append({
                "seed":         seed,
                "zone":         _zone(seed),
                "id":           team_raw.get("id", ""),
                "name":         team_raw.get("displayName", ""),
                "shortName":    team_raw.get("shortDisplayName", team_raw.get("name", "")),
                "abbreviation": team_raw.get("abbreviation", ""),
                "location":     team_raw.get("location", ""),
                "logo":         logo,
                "primaryColor": "#" + team_raw.get("color",          "1a1a2e"),
                "altColor":     "#" + team_raw.get("alternateColor", "f5822a"),
                "wins":         wins,
                "losses":       losses,
                "winPct":       round(win_pct, 3),
                "winPctDisplay": sd.get("winPercent", f"{win_pct:.3f}"),
                "gamesBack":    gb,
                "ppg":          ppg,
                "oppg":         oppg,
                "pointDiff":    diff,
                "homeRecord":   home_rec,
                "roadRecord":   road_rec,
                "vsDiv":        vs_div,
                "vsConf":       vs_conf,
                "lastTen":      last_ten,
                "streak":       _streak_info(streak_d),
                "overall":      overall,
                "clincher":     clincher,
            })

        # Sort by seed (ESPN already returns sorted, but be safe)
        teams.sort(key=lambda t: t["seed"])

        conferences.append({
            "name":         conf_name,
            "abbreviation": conf_abbr,
            "teams":        teams,
        })

    # League-wide power ranking (all 30 teams sorted by win%)
    all_teams = []
    for conf in conferences:
        for t in conf["teams"]:
            all_teams.append({**t, "conference": conf["abbreviation"]})
    all_teams.sort(key=lambda t: (-t["winPct"], -t["wins"]))
    for i, t in enumerate(all_teams, 1):
        t["leagueRank"] = i

    return {
        "conferences": conferences,
        "league":      all_teams,
    }


async def get_full_standings() -> dict:
    raw = await get_standings()
    return parse_full_standings(raw)
