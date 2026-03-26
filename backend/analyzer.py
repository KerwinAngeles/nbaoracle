import os
import json
import re
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

client = AsyncOpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ["OPENAI_BASE_URL"],
)
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o")


def _build_prompt(data: dict) -> str:
    record  = f"{data['wins']}-{data['losses']}"
    win_pct = f"{data['win_pct']:.1%}" if data["win_pct"] else "N/A"
    players_str    = ", ".join(data.get("key_players", [])[:10])    or "N/A"
    all_stars_str  = ", ".join(data.get("all_stars", []))           or "None identified"
    mvp_str        = ", ".join(data.get("mvp_candidates", []))      or "None"
    injuries_str   = ", ".join(data.get("key_injuries", []))        or "None reported"

    off_rtg = data.get("offensive_rating", "N/A")
    def_rtg = data.get("defensive_rating", "N/A")
    net_rtg = data.get("net_rating", data.get("point_diff", "N/A"))
    pace    = data.get("pace", "N/A")
    ts_pct  = f"{data['true_shooting_pct']:.1%}" if data.get("true_shooting_pct") else "N/A"

    champ_count = data.get("championship_count", 0)
    last_champ  = data.get("last_championship") or "Never"
    coaching    = data.get("coaching_rating", "N/A")
    trades      = data.get("trade_deadline_moves", "None")
    narrative   = data.get("season_narrative", "")

    return f"""You are the world's top NBA analytics expert. Analyze this team's 2025-26 championship prospects with deep, honest analysis.

━━━ ESPN LIVE DATA ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Team:                {data['name']}
Record:              {record}  ({win_pct} win rate)
Conference:          {data['conference']} — Rank #{data['conf_rank']}
Games Played:        {data['games_played']}
Home / Away:         {data['home_record']} / {data['away_record']}
Points Per Game:     {data['ppg']}
Opp. Points/Game:   {data['oppg']}
Point Differential:  {data.get('point_diff', 0):+.1f} per game
Field Goal %:        {data['fg_pct']}%
3-Point %:           {data['three_pct']}%
Assists / Game:      {data['apg']}
Rebounds / Game:     {data['rpg']}
Steals / Game:       {data['spg']}
Blocks / Game:       {data['bpg']}
Recent Form:         {data['recent_form']}  (last 10 games)
Full Roster:         {players_str}

━━━ AI-ENRICHED ADVANCED DATA ━━━━━━━━━━━━━━━━━━━━━
Offensive Rating:    {off_rtg}  (pts per 100 possessions)
Defensive Rating:    {def_rtg}  (pts allowed per 100 possessions)
Net Rating:          {net_rtg}
Pace:                {pace}  (possessions per 48 min)
True Shooting %:     {ts_pct}
All-Stars on roster: {all_stars_str}
MVP Candidates:      {mvp_str}
Key Injuries:        {injuries_str}
Coaching Rating:     {coaching}/10
Trade Deadline:      {trades}
Championships Won:   {champ_count}  (last: {last_champ})
Season Narrative:    {narrative}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Using ALL of the above data — both the live ESPN stats and the AI-enriched context — provide a rigorous championship analysis.

IMPORTANT CALIBRATION RULES for championshipProbability:
- There are 30 NBA teams; statistically the "average" team has ~3% chance.
- Only 1 team can win the championship each year.
- Typical range: elite contenders 15-35%, strong contenders 5-15%, average playoff teams 1-5%, bubble teams <2%.
- A team that is clear favorites might reach 30-40% MAX. Do not inflate.
- Base your probability on: conference rank, net rating, star power, health, and historical performance.
- playoffOdds should reflect realistic probability of making the postseason (top 8 conference).

Respond ONLY with valid JSON (no markdown fences, no extra text):
{{
  "championshipProbability": <integer 0-100>,
  "tier": "<one of: DYNASTY LEVEL | ELITE CONTENDER | STRONG CONTENDER | PLAYOFF TEAM | PLAY-IN TEAM | REBUILDING>",
  "tierEmoji": "<one emoji representing the tier>",
  "strengths": ["<specific strength 1>", "<specific strength 2>", "<specific strength 3>"],
  "weaknesses": ["<specific weakness 1>", "<specific weakness 2>", "<specific weakness 3>"],
  "pathToChampionship": "<3-4 sentences describing the realistic path to win the title>",
  "keyPlayer": "<full name of the single most critical player>",
  "keyPlayerRole": "<why this player is the X-factor in one sentence>",
  "xFactor": "<the one surprising element — could be a player, matchup, or circumstance>",
  "verdict": "<5-6 sentence expert narrative. Be direct, specific, and analytical. Mention player names.>",
  "radarScores": {{
    "offense": <0-100>,
    "defense": <0-100>,
    "starPower": <0-100>,
    "consistency": <0-100>,
    "depth": <0-100>,
    "clutch": <0-100>
  }},
  "playoffOdds": <0-100 probability of making playoffs>,
  "finalsForecast": "<the most likely opponent if they reach the Finals>"
}}"""


async def analyze_team(data: dict) -> dict:
    prompt = _build_prompt(data)

    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1200,
        )
        raw = response.choices[0].message.content.strip()
    except Exception as e:
        print(f"[analyzer] API call failed: {e}")
        return {
            "error": str(e),
            "championshipProbability": 0,
            "tier": "UNKNOWN",
            "tierEmoji": "❓",
            "strengths": [],
            "weaknesses": [],
            "pathToChampionship": "",
            "keyPlayer": "",
            "keyPlayerRole": "",
            "xFactor": "",
            "verdict": f"Analysis unavailable: {e}",
            "radarScores": {"offense": 50, "defense": 50, "starPower": 50,
                            "consistency": 50, "depth": 50, "clutch": 50},
            "playoffOdds": 50,
            "finalsForecast": "Unknown",
        }

    # Strip markdown fences if present
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    try:
        result = json.loads(raw)
        # Clamp probability values to valid ranges
        result["championshipProbability"] = max(0, min(100, int(result.get("championshipProbability", 0))))
        result["playoffOdds"]             = max(0, min(100, int(result.get("playoffOdds", 0))))
        # Clamp radar scores
        radar = result.get("radarScores", {})
        for k in ["offense", "defense", "starPower", "consistency", "depth", "clutch"]:
            radar[k] = max(0, min(100, int(radar.get(k, 50))))
        result["radarScores"] = radar
        return result
    except json.JSONDecodeError:
        # Best-effort: return with error flag
        return {
            "error": "Failed to parse AI response",
            "raw": raw,
            "championshipProbability": 0,
            "tier": "UNKNOWN",
            "tierEmoji": "❓",
            "strengths": [],
            "weaknesses": [],
            "pathToChampionship": "",
            "keyPlayer": "",
            "keyPlayerRole": "",
            "xFactor": "",
            "verdict": raw,
            "radarScores": {"offense": 50, "defense": 50, "starPower": 50,
                            "consistency": 50, "depth": 50, "clutch": 50},
            "playoffOdds": 50,
            "finalsForecast": "Unknown",
        }
