"""
Game predictor — uses AI to forecast NBA game outcomes.
Uses both teams' live ESPN stats to predict winner, score, margin, etc.
"""

import os
import json
import re
import asyncio
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

client = AsyncOpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ["OPENAI_BASE_URL"],
)
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o")


def _build_prediction_prompt(home: dict, away: dict, home_stats: dict, away_stats: dict, game: dict) -> str:
    def fmt(s: dict, is_home: bool) -> str:
        rest = s.get("rest_days", 1)
        rest_label = "Back-to-back" if rest <= 1 else f"{rest} days rest"
        pitp  = s.get("points_in_paint", 0)
        pitp_str = f"{pitp:.0f} PPG in paint" if pitp else "N/A"
        return (
            f"  Record         : {s.get('wins',0)}-{s.get('losses',0)}  ({s.get('conference','?')} #{s.get('conf_rank','?')})\n"
            f"  PPG / OPP PPG  : {s.get('ppg',0)} / {s.get('oppg',0)}\n"
            f"  Point Diff     : {s.get('point_diff',0):+.1f}\n"
            f"  FG% / 3P%      : {s.get('fg_pct',0)}% / {s.get('three_pct',0)}%\n"
            f"  APG / RPG      : {s.get('apg',0)} / {s.get('rpg',0)}\n"
            f"  SPG / BPG      : {s.get('spg',0)} / {s.get('bpg',0)}  (turnovers forced ≈ {s.get('turnovers_forced',0):.1f})\n"
            f"  Turnovers/game : {s.get('tov',0)}\n"
            f"  Points in Paint: {pitp_str}\n"
            f"  Form (last 10) : {s.get('recent_form','N/A')}\n"
            f"  Form (last 5)  : {s.get('last_5_form','N/A')}\n"
            f"  Home Record    : {s.get('home_record','N/A')}\n"
            f"  Away Record    : {s.get('away_record','N/A')}\n"
            f"  Streak         : {s.get('streak','N/A')}\n"
            f"  Rest           : {rest_label}  ({'playing at home' if is_home else 'traveling'})\n"
            f"  H2H this season: {s.get('h2h_vs_opponent','N/A')}"
        )

    odds_str = ""
    odds = game.get("odds", {})
    if odds.get("spread") not in (None, "N/A", ""):
        ml_home = odds.get("homeTeamOdds", "N/A")
        ml_away = odds.get("awayTeamOdds", "N/A")
        odds_str = (
            f"\nVEGAS ODDS: Spread={odds['spread']}  O/U={odds.get('overUnder','N/A')}"
            f"  ML Home={ml_home}  ML Away={ml_away}"
        )

    venue = game.get("venue", "N/A")

    # Altitude warning
    altitude_note = ""
    if game.get("homeIsAltitude"):
        altitude_note = f"\n⚠️  ALTITUDE FACTOR: {home['name']} play at ~1,609m (Denver). Visiting teams average ~2 fewer points and higher fatigue."

    # Timezone gap (how many hours the away team crosses)
    tz_order = {"ET": 0, "CT": 1, "MT": 2, "PT": 3}
    home_tz  = game.get("homeTimezone", "ET")
    away_tz  = game.get("awayTimezone", "ET")
    tz_gap   = tz_order.get(home_tz, 0) - tz_order.get(away_tz, 0)
    tz_note  = ""
    if tz_gap >= 2:
        tz_note = f"\n⚠️  TIMEZONE: Away team ({away['name']}, {away_tz}) crosses {tz_gap} time zones west — late-night body-clock disadvantage."
    elif tz_gap <= -2:
        tz_note = f"\n⚠️  TIMEZONE: Away team ({away['name']}, {away_tz}) crosses {abs(tz_gap)} time zones east — early morning body-clock disadvantage."

    # Injury report
    injury_lines = []
    for inj in game.get("injuries", []):
        injury_lines.append(f"  [{inj.get('team','')}] {inj.get('player','')} — {inj.get('status','')}")
    injury_str = "\n".join(injury_lines) if injury_lines else "  None reported"

    return f"""You are the world's top NBA game predictor with deep 2025-26 season knowledge.

Predict the outcome of this NBA matchup using only season stats — do NOT use knowledge of the actual final score.

━━━ MATCHUP ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
HOME: {home['name']} ({home['abbreviation']})
{fmt(home_stats, is_home=True)}

AWAY: {away['name']} ({away['abbreviation']})
{fmt(away_stats, is_home=False)}

━━━ CONTEXT ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VENUE: {venue}{odds_str}{altitude_note}{tz_note}

INJURY REPORT:
{injury_str}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CALIBRATION RULES:
- Predicted scores should be realistic NBA totals (typically 100-130 per team).
- homeWinProbability must account for home-court advantage (~3-4 pt boost).
- Back-to-back games reduce a team's win probability by ~5-8%.
- Altitude (Denver home) reduces visiting team scoring by ~2 pts.
- A team crossing 2+ time zones loses ~2-3% win probability.
- If a star player is OUT (injury), reduce that team's win probability significantly.
- confidence: HIGH if clear skill gap, MEDIUM if competitive, LOW if coin-flip.
- Be specific — mention player names and real matchup dynamics.

Respond ONLY with valid JSON (no markdown, no extra text):
{{
  "predictedWinner": "<full team name>",
  "winnerAbbr": "<abbreviation>",
  "loserAbbr": "<abbreviation>",
  "homeScore": <integer>,
  "awayScore": <integer>,
  "pointSpread": <positive integer — absolute margin>,
  "homeWinProbability": <0-100>,
  "confidence": "<HIGH|MEDIUM|LOW>",
  "keyMatchup": "<one sentence: the single most important player or positional battle>",
  "factors": ["<factor 1>", "<factor 2>", "<factor 3>", "<factor 4>"],
  "narrative": "<3-4 sentence expert analysis. Be direct, use player names, explain why.>",
  "predictedTotal": <homeScore + awayScore>,
  "pacePrediction": "<fast-paced|moderate|defensive battle>",
  "xFactor": "<one wild-card element that could flip the result>"
}}"""


async def predict_game(home: dict, away: dict, home_stats: dict, away_stats: dict, game: dict) -> dict:
    prompt = _build_prediction_prompt(home, away, home_stats, away_stats, game)

    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=800,
        )
        raw = response.choices[0].message.content.strip()
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
        result = json.loads(raw)

        # Clamp/validate
        result["homeWinProbability"] = max(0, min(100, int(result.get("homeWinProbability", 50))))
        result["homeScore"]  = max(70, min(160, int(result.get("homeScore",  110))))
        result["awayScore"]  = max(70, min(160, int(result.get("awayScore",  105))))
        result["pointSpread"] = abs(int(result.get("pointSpread", abs(result["homeScore"] - result["awayScore"]))))
        result["predictedTotal"] = result["homeScore"] + result["awayScore"]
        return result

    except Exception as e:
        print(f"[predictor] prediction failed: {e}")
        # Fallback: favor the team with better record
        home_w = home_stats.get("wins", 0)
        away_w = away_stats.get("wins", 0)
        home_wins = home_w >= away_w
        return {
            "predictedWinner":   home["name"] if home_wins else away["name"],
            "winnerAbbr":        home["abbreviation"] if home_wins else away["abbreviation"],
            "loserAbbr":         away["abbreviation"] if home_wins else home["abbreviation"],
            "homeScore":         112 if home_wins else 105,
            "awayScore":         105 if home_wins else 112,
            "pointSpread":       7,
            "homeWinProbability": 58 if home_wins else 42,
            "confidence":        "LOW",
            "keyMatchup":        "Data unavailable",
            "factors":           ["season record", "home court advantage"],
            "narrative":         "Prediction based on season records due to data limitations.",
            "predictedTotal":    217,
            "pacePrediction":    "moderate",
            "xFactor":           "N/A",
            "error":             str(e),
        }


async def predict_all_games(games: list[dict], standings_data: dict) -> list[dict]:
    """
    For each game, fetch both teams' stats concurrently, then run predictions
    for all games concurrently.
    """
    from scraper import get_team_quick_stats

    async def predict_one(game: dict) -> dict:
        home = game["home"]
        away = game["away"]

        home_stats, away_stats = await asyncio.gather(
            get_team_quick_stats(home["id"], standings_data, opponent_id=away["id"]),
            get_team_quick_stats(away["id"], standings_data, opponent_id=home["id"]),
            return_exceptions=True,
        )
        if isinstance(home_stats, Exception): home_stats = {}
        if isinstance(away_stats, Exception): away_stats = {}

        prediction = await predict_game(home, away, home_stats, away_stats, game)

        # If game is final, compute oracle accuracy
        actual_result = None
        if game["status"] == "STATUS_FINAL":
            try:
                h_score = int(home.get("score", 0) or 0)
                a_score = int(away.get("score", 0) or 0)
                actual_winner_abbr = home["abbreviation"] if h_score > a_score else away["abbreviation"]
                oracle_correct = prediction["winnerAbbr"] == actual_winner_abbr
                actual_result = {
                    "homeScore":    h_score,
                    "awayScore":    a_score,
                    "actualTotal":  h_score + a_score,
                    "actualMargin": abs(h_score - a_score),
                    "winnerAbbr":   actual_winner_abbr,
                    "oracleCorrect": oracle_correct,
                    "marginError":  abs(prediction["pointSpread"] - abs(h_score - a_score)),
                }
            except Exception:
                pass

        return {**game, "prediction": prediction, "actualResult": actual_result}

    return await asyncio.gather(*[predict_one(g) for g in games], return_exceptions=False)
