import asyncio
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from scraper import find_team, fetch_all, get_scoreboard, parse_scoreboard, get_standings
from ai_data import enrich_team_data
from analyzer import analyze_team
from predictor import predict_all_games
from boxscore import get_today_results
from standings_full import get_full_standings

FRONTEND_DIST = Path(__file__).parent.parent / "frontend" / "dist"

app = FastAPI(title="NeuralHoop")
app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")


class AnalyzeRequest(BaseModel):
    team: str


@app.get("/", response_class=HTMLResponse)
async def root():
    with open(FRONTEND_DIST / "index.html", encoding="utf-8") as f:
        return f.read()


@app.get("/teams")
async def list_teams():
    """Return all NBA team names for autocomplete."""
    from scraper import get_all_teams
    teams = await get_all_teams()
    return [
        {
            "name": t.get("displayName", ""),
            "abbreviation": t.get("abbreviation", ""),
            "logo": t.get("logos", [{}])[0].get("href", "") if t.get("logos") else "",
        }
        for t in teams
    ]


@app.get("/games/today")
async def games_today(date: str = Query(None, description="Date YYYYMMDD, defaults to today")):
    """Fetch today's NBA games and predict outcomes for each matchup."""
    # 1. Get scoreboard + standings (needed for team stats)


    scoreboard_raw, standings_raw = await asyncio.gather(
        get_scoreboard(date),
        get_standings(),
    )

    games = parse_scoreboard(scoreboard_raw)
    if not games:
        raise HTTPException(status_code=404, detail="No NBA games found for this date.")

    # 2. Predict all games concurrently
    results = await predict_all_games(games, standings_raw)

    # Summary stats
    total     = len(results)
    completed = sum(1 for g in results if g["status"] == "STATUS_FINAL")
    correct   = sum(1 for g in results if g.get("actualResult", {}) and g["actualResult"].get("oracleCorrect"))

    return {
        "date":          date or "today",
        "gamesCount":    total,
        "completedCount": completed,
        "oracleCorrect": correct,
        "oracleAccuracy": round(correct / completed * 100) if completed else None,
        "games":         results,
    }


@app.get("/standings/full")
async def standings_full():
    """Full NBA standings with all stats, zones, streaks and league ranking."""
    return await get_full_standings()


@app.get("/games/results")
async def games_results(date: str = Query(None, description="Date YYYYMMDD, defaults to today")):
    """Fetch today's NBA game results with full box scores and player statistics."""
    return await get_today_results(date)


@app.post("/analyze")
async def analyze(req: AnalyzeRequest):
    # 1. Find the team
    team = await find_team(req.team)
    if not team:
        raise HTTPException(status_code=404, detail=f"Team '{req.team}' not found. Try a full name like 'Los Angeles Lakers'.")

    # 2. Scrape real-time data from ESPN
    data = await fetch_all(team)

    # 3. Enrich with AI (advanced stats, All-Stars, injuries, franchise context)
    data = await enrich_team_data(data["name"], data)

    # 4. AI championship analysis using the full enriched dataset
    analysis = await analyze_team(data)

    return {
        "team": {
            "name":           data["name"],
            "abbreviation":   data["abbreviation"],
            "logo":           data["logo"],
            "primaryColor":   data["primaryColor"],
            "secondaryColor": data["secondaryColor"],
        },
        "stats": {
            "record":       f"{data['wins']}-{data['losses']}",
            "wins":         data["wins"],
            "losses":       data["losses"],
            "win_pct":      data["win_pct"],
            "conference":   data["conference"],
            "conf_rank":    data["conf_rank"],
            "games_played": data["games_played"],
            "home_record":  data["home_record"],
            "away_record":  data["away_record"],
            "ppg":          data["ppg"],
            "oppg":         data["oppg"],
            "point_diff":   data["point_diff"],
            "fg_pct":       data["fg_pct"],
            "three_pct":    data["three_pct"],
            "apg":          data["apg"],
            "rpg":          data["rpg"],
            "spg":          data["spg"],
            "bpg":          data["bpg"],
            "ft_pct":       data.get("ft_pct", 0),
            "tov":          data.get("tov", 0),
            "streak":       data.get("streak", "N/A"),
            "recent_form":  data["recent_form"],
            "key_players":  data["key_players"],
            # AI-enriched fields
            "all_stars":           data.get("all_stars", []),
            "mvp_candidates":      data.get("mvp_candidates", []),
            "key_injuries":        data.get("key_injuries", []),
            "offensive_rating":    data.get("offensive_rating"),
            "defensive_rating":    data.get("defensive_rating"),
            "net_rating":          data.get("net_rating"),
            "pace":                data.get("pace"),
            "championship_count":  data.get("championship_count", 0),
            "last_championship":   data.get("last_championship"),
            "coaching_rating":     data.get("coaching_rating"),
            "season_narrative":    data.get("season_narrative", ""),
            "trade_deadline_moves": data.get("trade_deadline_moves", "None"),
        },
        "analysis": analysis,
    }
