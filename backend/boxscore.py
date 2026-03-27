"""
NBA Box Score module — fetches completed game results + player stats via ESPN.

Endpoints used:
  Summary/Box Score : site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={id}
  Scoreboard        : (reuses scraper.get_scoreboard)
"""

import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo
from scraper import _get, get_scoreboard, parse_scoreboard

ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"


async def get_game_summary(game_id: str) -> dict:
    try:
        return await _get(f"{ESPN_BASE}/summary", {"event": game_id})
    except Exception as e:
        print(f"[boxscore] summary fetch error for {game_id}: {e}")
        return {}


def _parse_line_score(data: dict) -> list[dict]:
    """Extract quarter-by-quarter scores for both teams."""
    results = []
    try:
        teams_raw = data.get("header", {}).get("competitions", [{}])[0].get("competitors", [])
        box = data.get("boxscore", {})
        line_scores = box.get("teams", [])

        for i, team_raw in enumerate(teams_raw):
            team = team_raw.get("team", {})
            quarters = []
            # linescores come from the competitors array
            for ls in team_raw.get("linescores", []):
                quarters.append(ls.get("displayValue", "-"))
            results.append({
                "team":         team.get("displayName", ""),
                "abbreviation": team.get("abbreviation", ""),
                "logo":         team.get("logos", [{}])[0].get("href", "") if team.get("logos") else "",
                "primaryColor": "#" + team.get("color", "1a1a2e"),
                "score":        int(team_raw.get("score", 0) or 0),
                "winner":       team_raw.get("winner", False),
                "homeAway":     team_raw.get("homeAway", ""),
                "quarters":     quarters,
                "record":       (team_raw.get("records") or [{}])[0].get("summary", ""),
            })
    except Exception as e:
        print(f"[boxscore] linescore parse error: {e}")
    return results


def _parse_player_stats(data: dict) -> list[dict]:
    """
    Parse box score into two teams with player stats.
    Returns list of { team, abbreviation, logo, primaryColor, players: [...] }
    """
    teams_out = []
    try:
        box_players = data.get("boxscore", {}).get("players", [])
        for team_section in box_players:
            team_info = team_section.get("team", {})
            logos = team_info.get("logos", [])
            logo  = logos[0].get("href", "") if logos else ""
            team_obj = {
                "team":         team_info.get("displayName", ""),
                "abbreviation": team_info.get("abbreviation", ""),
                "logo":         logo,
                "primaryColor": "#" + team_info.get("color", "1a1a2e"),
                "players":      [],
            }

            stats_groups = team_section.get("statistics", [])
            if not stats_groups:
                teams_out.append(team_obj)
                continue

            # First stats group usually has all players
            group = stats_groups[0]
            labels  = group.get("labels", [])    # e.g. ["MIN","FG","3PT","FT","OREB","DREB","REB","AST","STL","BLK","TO","PF","+/-","PTS"]
            athletes = group.get("athletes", [])

            for athlete in athletes:
                athlete_info = athlete.get("athlete", {})
                raw_stats    = athlete.get("stats", [])
                did_not_play = athlete.get("didNotPlay", False)
                reason       = athlete.get("reason", "")

                stat_map = {labels[i]: raw_stats[i] for i in range(min(len(labels), len(raw_stats)))}

                # Parse shooting splits: "5-12" → made, att, pct
                def _split(s: str):
                    if not s or "-" not in s:
                        return {"made": 0, "att": 0, "pct": 0.0}
                    parts = s.split("-")
                    m, a = int(parts[0] or 0), int(parts[1] or 0)
                    return {"made": m, "att": a, "pct": round(m / a * 100, 1) if a else 0.0}

                pts  = int(stat_map.get("PTS", 0) or 0)
                reb  = int(stat_map.get("REB", 0) or 0)
                ast  = int(stat_map.get("AST", 0) or 0)
                stl  = int(stat_map.get("STL", 0) or 0)
                blk  = int(stat_map.get("BLK", 0) or 0)
                to   = int(stat_map.get("TO", 0)  or 0)
                pf   = int(stat_map.get("PF", 0)  or 0)
                plus = stat_map.get("+/-", "0") or "0"
                plus_minus = int(plus) if str(plus).lstrip("-").isdigit() else 0
                oreb = int(stat_map.get("OREB", 0) or 0)
                dreb = int(stat_map.get("DREB", 0) or 0)
                mins = stat_map.get("MIN", "-")

                fg  = _split(stat_map.get("FG",  "0-0"))
                tpt = _split(stat_map.get("3PT", "0-0"))
                ft  = _split(stat_map.get("FT",  "0-0"))

                # Performance badge
                badge = None
                if pts >= 40:                              badge = "ELITE"
                elif pts >= 30:                            badge = "FIRE"
                elif pts >= 20:                            badge = "HOT"
                elif pts >= 10 and reb >= 10 and ast >= 10: badge = "TRIPLE-DBL"
                elif pts >= 10 and reb >= 10:              badge = "DBL-DBL"
                elif pts >= 10 and ast >= 10:              badge = "DBL-DBL"
                elif stl >= 4 or blk >= 4:                 badge = "LOCKDOWN"

                player = {
                    "id":         athlete_info.get("id", ""),
                    "name":       athlete_info.get("displayName", ""),
                    "shortName":  athlete_info.get("shortName", athlete_info.get("displayName", "")),
                    "jersey":     athlete_info.get("jersey", ""),
                    "position":   athlete_info.get("position", {}).get("abbreviation", ""),
                    "headshot":   athlete_info.get("headshot", {}).get("href", "") if athlete_info.get("headshot") else "",
                    "starter":    athlete.get("starter", False),
                    "didNotPlay": did_not_play,
                    "reason":     reason,
                    "mins":       mins,
                    "pts":        pts,
                    "reb":        reb,
                    "ast":        ast,
                    "stl":        stl,
                    "blk":        blk,
                    "to":         to,
                    "pf":         pf,
                    "plusMinus":  plus_minus,
                    "oreb":       oreb,
                    "dreb":       dreb,
                    "fg":         fg,
                    "threePoint": tpt,
                    "ft":         ft,
                    "badge":      badge,
                }
                team_obj["players"].append(player)

            # Sort: starters first, then by points desc
            team_obj["players"].sort(key=lambda p: (not p["starter"], -p["pts"]))
            teams_out.append(team_obj)

    except Exception as e:
        print(f"[boxscore] player stats parse error: {e}")
    return teams_out


def _top_performers(teams: list[dict]) -> list[dict]:
    """Pick standout players across both teams."""
    all_players = []
    for team in teams:
        for p in team["players"]:
            if p["didNotPlay"] or p["pts"] == 0:
                continue
            all_players.append({**p, "teamAbbr": team["abbreviation"], "teamColor": team["primaryColor"]})

    # Sort by combined impact score
    def _impact(p):
        return p["pts"] * 1.0 + p["reb"] * 1.2 + p["ast"] * 1.5 + p["stl"] * 3 + p["blk"] * 2.5

    all_players.sort(key=_impact, reverse=True)
    return all_players[:5]


async def get_today_results(date_str: str = None) -> dict:
    """
    Fetch all completed games for today with full box scores.
    Returns structured response with game results + player stats.
    """
    scoreboard_raw = await get_scoreboard(date_str)
    games = parse_scoreboard(scoreboard_raw)

    if not games:
        return {"date": date_str or "today", "gamesCount": 0, "games": [], "topPerformers": []}

    completed = [g for g in games if g["status"] == "STATUS_FINAL"]
    in_progress = [g for g in games if g["status"] == "STATUS_IN_PROGRESS"]
    scheduled = [g for g in games if g["status"] not in ("STATUS_FINAL", "STATUS_IN_PROGRESS")]

    # Fetch box scores for completed + in-progress games concurrently
    active_games = completed + in_progress
    summaries = await asyncio.gather(
        *[get_game_summary(g["gameId"]) for g in active_games],
        return_exceptions=True,
    )

    result_games = []
    all_top_performers = []

    for i, game in enumerate(active_games):
        summary = summaries[i] if not isinstance(summaries[i], Exception) else {}

        line_scores  = _parse_line_score(summary)
        player_teams = _parse_player_stats(summary)
        tops         = _top_performers(player_teams)
        all_top_performers.extend(tops[:2])  # grab top 2 per game

        # Merge linescore into base game info
        home_line = next((t for t in line_scores if t["homeAway"] == "home"), {})
        away_line = next((t for t in line_scores if t["homeAway"] == "away"), {})

        result_games.append({
            **game,
            "homeQuarters": home_line.get("quarters", []),
            "awayQuarters": away_line.get("quarters", []),
            "playerStats":  player_teams,
        })

    # Add scheduled games (no box score)
    for game in scheduled:
        result_games.append({**game, "homeQuarters": [], "awayQuarters": [], "playerStats": []})

    # Global top performers: sort by impact score
    def _impact(p):
        return p["pts"] * 1.0 + p["reb"] * 1.2 + p["ast"] * 1.5 + p["stl"] * 3 + p["blk"] * 2.5

    all_top_performers.sort(key=_impact, reverse=True)
    # Deduplicate by player id
    seen = set()
    unique_tops = []
    for p in all_top_performers:
        if p["id"] not in seen:
            seen.add(p["id"])
            unique_tops.append(p)

    return {
        "date":           date_str or datetime.now(ZoneInfo("America/New_York")).strftime("%Y%m%d"),
        "gamesCount":     len(games),
        "completedCount": len(completed),
        "inProgressCount": len(in_progress),
        "scheduledCount": len(scheduled),
        "games":          result_games,
        "topPerformers":  unique_tops[:8],
    }
