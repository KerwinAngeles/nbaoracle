"""
NBA data scraper — uses ESPN public APIs for live 2025-26 season data.

Endpoints used:
  Teams list  : site.api.espn.com  /apis/site/v2/sports/basketball/nba/teams
  Standings   : site.web.api.espn.com /apis/v2/sports/basketball/nba/standings
  Team stats  : site.api.espn.com  /apis/site/v2/sports/basketball/nba/teams/{id}/statistics
  Roster      : site.api.espn.com  /apis/site/v2/sports/basketball/nba/teams/{id}/roster
  Schedule    : site.api.espn.com  /apis/site/v2/sports/basketball/nba/teams/{id}/schedule
"""

import httpx
import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo
from difflib import get_close_matches
from typing import Optional

ESPN_BASE  = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
ESPN_WEB   = "https://site.web.api.espn.com/apis/v2/sports/basketball/nba"
SEASON     = "2026"
HEADERS    = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

# ── Static enrichment tables ──────────────────────────────────────────────────

# Only Denver has a meaningful altitude disadvantage for visiting teams (~1,609 m)
_ALTITUDE_TEAMS = {"DEN"}

# Timezone of each team's home arena (ET = base; CT = ET-1; MT = ET-2; PT = ET-3)
_TEAM_TIMEZONE: dict[str, str] = {
    "BOS": "ET", "NYK": "ET", "BKN": "ET", "PHI": "ET", "TOR": "ET",
    "MIA": "ET", "ATL": "ET", "CHA": "ET", "ORL": "ET", "WAS": "ET",
    "CLE": "ET", "DET": "ET", "IND": "ET", "MIL": "ET",
    "CHI": "CT", "MEM": "CT", "NOP": "CT", "SAS": "CT",
    "HOU": "CT", "DAL": "CT", "MIN": "CT", "OKC": "CT",
    "DEN": "MT", "UTA": "MT", "PHX": "MT",
    "LAL": "PT", "LAC": "PT", "GSW": "PT", "SAC": "PT", "POR": "PT",
}


# ── HTTP helper ────────────────────────────────────────────────────────────────

async def _get(url: str, params: dict = None) -> dict:
    async with httpx.AsyncClient(headers=HEADERS, timeout=18, follow_redirects=True) as c:
        r = await c.get(url, params=params)
        r.raise_for_status()
        return r.json()


# ── Team discovery (ESPN teams endpoint) ──────────────────────────────────────

async def get_all_teams() -> list[dict]:
    data = await _get(f"{ESPN_BASE}/teams", {"limit": "32"})
    return [t["team"] for t in data["sports"][0]["leagues"][0]["teams"]]


async def find_team(query: str) -> Optional[dict]:
    teams = await get_all_teams()
    q = query.lower().strip()

    for team in teams:
        candidates = [
            team.get("displayName", ""),
            team.get("name", ""),
            team.get("abbreviation", ""),
            team.get("nickname", ""),
            team.get("shortDisplayName", ""),
            team.get("location", ""),
        ]
        if any(q == c.lower() or q in c.lower() for c in candidates):
            return team

    names = [t.get("displayName", "").lower() for t in teams]
    close = get_close_matches(q, names, n=1, cutoff=0.35)
    if close:
        for team in teams:
            if team.get("displayName", "").lower() == close[0]:
                return team
    return None


# ── Standings (site.web.api.espn.com — returns current 2025-26 data) ──────────

async def get_standings() -> dict:
    return await _get(
        f"{ESPN_WEB}/standings",
        {"region": "us", "lang": "en", "season": SEASON, "seasontype": "2"},
    )


def _parse_standings(standings_data: dict, team_id: str) -> dict:
    result = {
        "conference": "Unknown", "conf_rank": "N/A",
        "wins": 0, "losses": 0, "win_pct": 0.0,
        "games_played": 0, "ppg": 0.0, "oppg": 0.0, "point_diff": 0.0,
        "home_record": "N/A", "away_record": "N/A", "streak": "N/A",
    }
    try:
        for conf in standings_data.get("children", []):
            for rank, entry in enumerate(conf.get("standings", {}).get("entries", []), 1):
                if str(entry.get("team", {}).get("id")) != str(team_id):
                    continue

                result["conference"] = conf.get("name", "Unknown")

                stats = {s["name"]: s.get("value", 0) for s in entry.get("stats", []) if "value" in s}
                # Use official playoff seed from the data, fall back to loop rank
                result["conf_rank"] = int(stats.get("playoffSeed", rank))

                result["wins"]        = int(stats.get("wins", 0))
                result["losses"]      = int(stats.get("losses", 0))
                result["win_pct"]     = float(stats.get("winPercent", stats.get("leagueWinPercent", 0)))
                result["games_played"] = result["wins"] + result["losses"]
                result["ppg"]         = round(float(stats.get("avgPointsFor", 0)), 1)
                result["oppg"]        = round(float(stats.get("avgPointsAgainst", 0)), 1)
                result["point_diff"]  = round(float(stats.get("differential", 0)), 1)

                # Streak display value
                for s in entry.get("stats", []):
                    if s.get("name") == "streak":
                        result["streak"] = s.get("displayValue", "N/A")

                return result
    except Exception as e:
        print(f"[scraper] standings parse error: {e}")
    return result


# ── Team statistics (per-game: FG%, 3P%, APG, RPG, SPG, BPG) ─────────────────

async def get_team_statistics(team_id: str) -> dict:
    try:
        return await _get(f"{ESPN_BASE}/teams/{team_id}/statistics")
    except Exception as e:
        print(f"[scraper] statistics fetch error: {e}")
        return {}


def _parse_statistics(data: dict) -> dict:
    flat: dict = {}
    try:
        cats = data["results"]["stats"]["categories"]
        for cat in cats:
            for s in cat.get("stats", []):
                flat[s["name"]] = s.get("value", 0)
    except Exception:
        pass
    return flat


# ── Roster ────────────────────────────────────────────────────────────────────

async def get_roster(team_id: str) -> list[str]:
    try:
        data = await _get(f"{ESPN_BASE}/teams/{team_id}/roster")
        players = []
        athletes = data.get("athletes", [])
        for p in athletes:
            # Flat list format
            name = p.get("fullName") or p.get("displayName", "")
            if name:
                players.append(name)
                continue
            # Grouped format (fallback)
            for item in p.get("items", []):
                n = item.get("fullName") or item.get("displayName", "")
                if n:
                    players.append(n)
        return players[:18]
    except Exception as e:
        print(f"[scraper] roster fetch error: {e}")
        return []


# ── Schedule → recent form ────────────────────────────────────────────────────

async def get_schedule(team_id: str) -> dict:
    try:
        return await _get(f"{ESPN_BASE}/teams/{team_id}/schedule", {"season": SEASON})
    except Exception as e:
        print(f"[scraper] schedule fetch error: {e}")
        return {}


def _parse_rest_days(schedule_data: dict) -> int:
    """Days since the team's last completed game (= rest entering today's game)."""
    today = datetime.now(ZoneInfo("America/New_York")).date()
    last_game_date = None
    try:
        for event in schedule_data.get("events", []):
            comp = event.get("competitions", [{}])[0]
            if not comp.get("status", {}).get("type", {}).get("completed", False):
                continue
            date_str = event.get("date", "")
            if not date_str:
                continue
            game_date = datetime.fromisoformat(date_str.replace("Z", "+00:00")).date()
            if game_date < today and (last_game_date is None or game_date > last_game_date):
                last_game_date = game_date
    except Exception:
        pass
    if last_game_date is None:
        return 1
    return max(0, (today - last_game_date).days)


def _parse_head_to_head(schedule_data: dict, team_id: str, opponent_id: str) -> str:
    """Season W-L record against a specific opponent."""
    wins = losses = 0
    try:
        for event in schedule_data.get("events", []):
            comp = event.get("competitions", [{}])[0]
            if not comp.get("status", {}).get("type", {}).get("completed", False):
                continue
            competitor_ids = [str(c.get("team", {}).get("id", "")) for c in comp.get("competitors", [])]
            if str(opponent_id) not in competitor_ids:
                continue
            for c in comp.get("competitors", []):
                if str(c.get("team", {}).get("id", "")) == str(team_id):
                    if c.get("winner"):
                        wins += 1
                    else:
                        losses += 1
    except Exception:
        pass
    if wins + losses == 0:
        return "No previous meetings this season"
    return f"{wins}-{losses} this season"


def _parse_recent_form(schedule_data: dict, team_id: str, n: int = 10) -> str:
    form = []
    try:
        events = schedule_data.get("events", [])
        for event in events:
            comp = event.get("competitions", [{}])[0]
            if not comp.get("status", {}).get("type", {}).get("completed", False):
                continue
            for competitor in comp.get("competitors", []):
                if str(competitor.get("team", {}).get("id")) == str(team_id):
                    form.append("W" if competitor.get("winner") else "L")
                    break
    except Exception:
        pass
    return "".join(form[-n:]) if form else "N/A"


def _parse_home_away(schedule_data: dict, team_id: str) -> tuple[str, str]:
    home_w = home_l = away_w = away_l = 0
    try:
        for event in schedule_data.get("events", []):
            comp = event.get("competitions", [{}])[0]
            if not comp.get("status", {}).get("type", {}).get("completed", False):
                continue
            for c in comp.get("competitors", []):
                if str(c.get("team", {}).get("id")) != str(team_id):
                    continue
                won = c.get("winner", False)
                if c.get("homeAway") == "home":
                    if won: home_w += 1
                    else:   home_l += 1
                else:
                    if won: away_w += 1
                    else:   away_l += 1
    except Exception:
        pass
    home = f"{home_w}-{home_l}" if (home_w + home_l) > 0 else "N/A"
    away = f"{away_w}-{away_l}" if (away_w + away_l) > 0 else "N/A"
    return home, away


# ── Today's scoreboard ────────────────────────────────────────────────────────

async def get_scoreboard(date_str: str = None) -> dict:
    """Fetch NBA scoreboard. date_str format: YYYYMMDD (defaults to today in ET)."""
    # Always pass an explicit date — without it ESPN may return yesterday's results
    if not date_str:
        date_str = datetime.now(ZoneInfo("America/New_York")).strftime("%Y%m%d")
    params = {"limit": "20", "dates": date_str}
    try:
        return await _get(f"{ESPN_BASE}/scoreboard", params)
    except Exception as e:
        print(f"[scraper] scoreboard fetch error: {e}")
        return {}


def parse_scoreboard(data: dict) -> list[dict]:
    """Parse scoreboard → list of game dicts with team info + actual scores."""
    games = []
    for event in data.get("events", []):
        comp = event.get("competitions", [{}])[0]
        status_obj = comp.get("status", {}).get("type", {})
        status      = status_obj.get("name", "")        # STATUS_SCHEDULED / STATUS_IN_PROGRESS / STATUS_FINAL
        short_detail = status_obj.get("shortDetail", "")

        competitors = comp.get("competitors", [])
        if len(competitors) < 2:
            continue

        teams_raw = {c["homeAway"]: c for c in competitors}
        home_raw  = teams_raw.get("home", competitors[0])
        away_raw  = teams_raw.get("away", competitors[1])

        def _team(raw: dict) -> dict:
            t = raw.get("team", {})
            logos = t.get("logos", []) or t.get("logo", "")
            logo  = logos[0].get("href", "") if isinstance(logos, list) and logos else (logos if isinstance(logos, str) else "")
            rec   = (raw.get("records") or [{}])[0].get("summary", "?")
            return {
                "id":           t.get("id", ""),
                "name":         t.get("displayName", t.get("name", "")),
                "abbreviation": t.get("abbreviation", ""),
                "logo":         logo,
                "primaryColor": "#" + t.get("color", "1a1a2e"),
                "record":       rec,
                "score":        raw.get("score"),
                "winner":       raw.get("winner", False),
            }

        odds_list = comp.get("odds", [])
        odds_obj  = odds_list[0] if odds_list else {}

        # Injury report: list of {player, team_abbr, status}
        injuries = []
        for inj in comp.get("injuries", []):
            for player_inj in inj.get("injuries", [inj]) if "injuries" in inj else [inj]:
                name   = player_inj.get("athlete", {}).get("displayName", "")
                status = player_inj.get("status", "")
                team_a = player_inj.get("team", {}).get("abbreviation", "")
                if name and status:
                    injuries.append({"player": name, "team": team_a, "status": status})

        home_team = _team(home_raw)
        away_team = _team(away_raw)

        games.append({
            "gameId":      event.get("id", ""),
            "name":        event.get("name", ""),
            "date":        event.get("date", ""),
            "status":      status,
            "shortDetail": short_detail,
            "venue":       comp.get("venue", {}).get("fullName", "N/A"),
            "home":        home_team,
            "away":        away_team,
            "injuries":    injuries,
            "homeIsAltitude": home_team["abbreviation"] in _ALTITUDE_TEAMS,
            "homeTimezone":   _TEAM_TIMEZONE.get(home_team["abbreviation"], "ET"),
            "awayTimezone":   _TEAM_TIMEZONE.get(away_team["abbreviation"], "ET"),
            "odds": {
                "spread":       odds_obj.get("details", "N/A"),
                "overUnder":    odds_obj.get("overUnder", "N/A"),
                "homeTeamOdds": odds_obj.get("homeTeamOdds", {}).get("moneyLine", "N/A"),
                "awayTeamOdds": odds_obj.get("awayTeamOdds", {}).get("moneyLine", "N/A"),
            },
        })
    return games


async def get_team_quick_stats(team_id: str, standings_data: dict, opponent_id: str = None) -> dict:
    """Return lightweight stats for prediction (standings + per-game + schedule-based factors)."""
    standing = _parse_standings(standings_data, team_id)

    stats_raw, schedule_data = await asyncio.gather(
        get_team_statistics(team_id),
        get_schedule(team_id),
        return_exceptions=True,
    )
    if isinstance(stats_raw, Exception):     stats_raw = {}
    if isinstance(schedule_data, Exception): schedule_data = {}

    try:
        flat = _parse_statistics(stats_raw)
        def _pct(v):
            v = float(v)
            return round(v * 100 if v <= 1.0 else v, 1)
        ppg  = standing["ppg"] or round(float(flat.get("avgPoints", 0)), 1)
        oppg = standing["oppg"] or 0.0
        fg   = _pct(flat.get("fieldGoalPct", 0))
        tp   = _pct(flat.get("threePointFieldGoalPct", flat.get("threePointPct", 0)))
        apg  = round(float(flat.get("avgAssists", 0)), 1)
        rpg  = round(float(flat.get("avgRebounds", 0)), 1)
        spg  = round(float(flat.get("avgSteals", 0)), 1)
        bpg  = round(float(flat.get("avgBlocks", 0)), 1)
        tov  = round(float(flat.get("avgTurnovers", 0)), 1)
        pitp = round(float(flat.get("pointsInThePaint", flat.get("avgPointsInThePaint", 0))), 1)
        tov_forced = round(spg + bpg * 0.4, 1)  # composite: steals + weighted blocks
    except Exception:
        ppg = oppg = fg = tp = apg = rpg = spg = bpg = tov = pitp = tov_forced = 0.0

    rest_days = _parse_rest_days(schedule_data)
    last_5    = _parse_recent_form(schedule_data, team_id, n=5)
    h2h       = _parse_head_to_head(schedule_data, team_id, opponent_id) if opponent_id else "N/A"

    return {
        **standing,
        "ppg": ppg, "oppg": oppg,
        "fg_pct": fg, "three_pct": tp,
        "apg": apg, "rpg": rpg, "spg": spg, "bpg": bpg,
        "tov": tov,
        "points_in_paint": pitp,
        "turnovers_forced": tov_forced,
        "rest_days":  rest_days,
        "last_5_form": last_5,
        "h2h_vs_opponent": h2h,
    }


# ── Master fetch: runs all requests concurrently ──────────────────────────────

async def fetch_all(team: dict) -> dict:
    team_id = team["id"]

    standings, statistics, roster, schedule = await asyncio.gather(
        get_standings(),
        get_team_statistics(team_id),
        get_roster(team_id),
        get_schedule(team_id),
        return_exceptions=True,
    )

    standings  = standings  if isinstance(standings,  dict) else {}
    statistics = statistics if isinstance(statistics, dict) else {}
    roster     = roster     if isinstance(roster,     list) else []
    schedule   = schedule   if isinstance(schedule,   dict) else {}

    standing_info = _parse_standings(standings, team_id)
    stats_flat    = _parse_statistics(statistics)
    form          = _parse_recent_form(schedule, team_id)
    home_rec, away_rec = _parse_home_away(schedule, team_id)

    # PPG: prefer standings (most accurate); fall back to stats endpoint
    ppg  = standing_info["ppg"]  or round(float(stats_flat.get("avgPoints", 0)), 1)
    oppg = standing_info["oppg"] or 0.0

    # ESPN returns shooting % as decimals (0.0–1.0); multiply by 100 → percentage
    def _pct(val: float) -> float:
        return round(val * 100 if val <= 1.0 else val, 1)

    fg_pct    = _pct(float(stats_flat.get("fieldGoalPct",           0)))
    three_pct = _pct(float(stats_flat.get("threePointFieldGoalPct", stats_flat.get("threePointPct", 0))))
    ft_pct    = _pct(float(stats_flat.get("freeThrowPct",           0)))
    apg       = round(float(stats_flat.get("avgAssists",             0)), 1)
    rpg       = round(float(stats_flat.get("avgRebounds",            0)), 1)
    spg       = round(float(stats_flat.get("avgSteals",              0)), 1)
    bpg       = round(float(stats_flat.get("avgBlocks",              0)), 1)
    tov       = round(float(stats_flat.get("avgTurnovers",           0)), 1)

    logo       = team.get("logos", [{}])[0].get("href", "") if team.get("logos") else ""
    team_color  = "#" + team.get("color",          "1a1a2e")
    team_color2 = "#" + team.get("alternateColor", "f5822a")

    return {
        "id":            team_id,
        "name":          team.get("displayName", ""),
        "abbreviation":  team.get("abbreviation", ""),
        "logo":          logo,
        "primaryColor":  team_color,
        "secondaryColor": team_color2,
        # Standings
        "conference":    standing_info["conference"],
        "conf_rank":     standing_info["conf_rank"],
        "wins":          standing_info["wins"],
        "losses":        standing_info["losses"],
        "win_pct":       standing_info["win_pct"],
        "games_played":  standing_info["games_played"],
        "streak":        standing_info["streak"],
        "home_record":   home_rec,
        "away_record":   away_rec,
        # Scoring
        "ppg":           ppg,
        "oppg":          oppg,
        "point_diff":    standing_info["point_diff"],
        # Shooting / per-game stats
        "fg_pct":        fg_pct,
        "three_pct":     three_pct,
        "ft_pct":        ft_pct,
        "apg":           apg,
        "rpg":           rpg,
        "spg":           spg,
        "bpg":           bpg,
        "tov":           tov,
        # Roster / form
        "recent_form":   form,
        "key_players":   roster,
    }
