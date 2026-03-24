"""
AI-powered data enrichment.
Uses the provided OpenAI-compatible API to fetch advanced stats and context
that ESPN's public API does not expose (offensive/defensive ratings,
All-Stars, injuries, MVP candidates, historical context, etc.).
"""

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


def _build_data_prompt(team_name: str, espn: dict) -> str:
    players_str = ", ".join(espn.get("key_players", [])[:10]) or "Unknown"
    return f"""You are an NBA data analyst with deep knowledge of the 2025-26 season.

I already have this real-time data from ESPN for the {team_name}:
  Record       : {espn.get('wins', '?')}-{espn.get('losses', '?')}
  Conference   : {espn.get('conference', '?')} — Rank #{espn.get('conf_rank', '?')}
  PPG / OPP PPG: {espn.get('ppg', '?')} / {espn.get('oppg', '?')}
  FG% / 3P%    : {espn.get('fg_pct', '?')}% / {espn.get('three_pct', '?')}%
  APG / RPG    : {espn.get('apg', '?')} / {espn.get('rpg', '?')}
  Recent form  : {espn.get('recent_form', 'N/A')} (last 10 games)
  Roster       : {players_str}

Using your knowledge of the {team_name} and the 2025-26 NBA season, provide the
following enriched data. Be precise and realistic:
- Do NOT fabricate player stats or box scores.
- Offensive/defensive ratings should be consistent with the ESPN record shown above.
- A team with a positive point differential should have a net_rating > 0.
- championship_count must be the verified historical total for this franchise.
- key_injuries should only include currently injured players you are confident about.

Respond ONLY with valid JSON (no markdown, no extra text):
{{
  "offensive_rating":   <estimated per-100-possessions offensive rating, e.g. 118.4>,
  "defensive_rating":   <estimated per-100-possessions defensive rating, e.g. 112.1>,
  "net_rating":         <offensive_rating minus defensive_rating>,
  "pace":               <possessions per 48 min, typically 95-103>,
  "true_shooting_pct":  <TS% as decimal, e.g. 0.589>,
  "all_stars":          [<full names of All-Star caliber players on this roster>],
  "mvp_candidates":     [<MVP candidates on this team this season, or empty list>],
  "key_injuries":       [<names of currently injured players, or empty list>],
  "championship_count": <total NBA championships won in franchise history>,
  "last_championship":  <year of last championship as integer, or null>,
  "franchise_tier":     "<one of: Historic Franchise | Established Franchise | Developing Franchise>",
  "roster_avg_age":     <estimated average age of main rotation players>,
  "home_court_advantage": <1-10 rating of crowd/arena impact>,
  "coaching_rating":    <1-10 rating of head coach this season>,
  "trade_deadline_moves": "<brief note on any significant moves made this season, or 'None'>",
  "season_narrative":   "<2-3 sentence summary of this team's 2025-26 story so far>"
}}"""


async def enrich_team_data(team_name: str, espn_data: dict) -> dict:
    """
    Call the AI API to get advanced stats and context ESPN doesn't provide.
    Returns a dict merged into the ESPN data. Falls back gracefully on errors.
    """
    prompt = _build_data_prompt(team_name, espn_data)

    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,   # low temp → factual, consistent
            max_tokens=700,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
        ai_extra = json.loads(raw)
    except Exception as e:
        # Non-fatal: return empty enrichment
        print(f"[ai_data] enrichment failed: {e}")
        ai_extra = {}

    # Merge: AI fills in fields that ESPN left empty/zero
    merged = dict(espn_data)

    # Advanced stats
    merged["offensive_rating"]    = ai_extra.get("offensive_rating")
    merged["defensive_rating"]    = ai_extra.get("defensive_rating")
    merged["net_rating"]          = ai_extra.get("net_rating") or espn_data.get("point_diff")
    merged["pace"]                = ai_extra.get("pace")
    merged["true_shooting_pct"]   = ai_extra.get("true_shooting_pct")

    # Roster intelligence
    merged["all_stars"]           = ai_extra.get("all_stars", [])
    merged["mvp_candidates"]      = ai_extra.get("mvp_candidates", [])
    merged["key_injuries"]        = ai_extra.get("key_injuries", [])
    merged["roster_avg_age"]      = ai_extra.get("roster_avg_age")

    # Franchise context
    merged["championship_count"]  = ai_extra.get("championship_count", 0)
    merged["last_championship"]   = ai_extra.get("last_championship")
    merged["franchise_tier"]      = ai_extra.get("franchise_tier", "")

    # Coaching / environment
    merged["home_court_advantage"] = ai_extra.get("home_court_advantage")
    merged["coaching_rating"]      = ai_extra.get("coaching_rating")
    merged["trade_deadline_moves"] = ai_extra.get("trade_deadline_moves", "None")
    merged["season_narrative"]     = ai_extra.get("season_narrative", "")

    return merged
