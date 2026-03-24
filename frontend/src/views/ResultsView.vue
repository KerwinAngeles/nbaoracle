<template>
  <div class="results-view" ref="viewRoot">

    <!-- Top bar ─────────────────────────────────────────── -->
    <header class="results-header">
      <button class="btn-back btn-neon" @click="$emit('back')">
        <span>← BACK</span>
      </button>
      <div class="header-brand">
        <span class="brand-dot"></span>
        NEURALHOOP
        <span class="brand-dot"></span>
      </div>
      <div class="header-season">2025-26 SEASON</div>
    </header>

    <!-- Hero team banner ───────────────────────────────── -->
    <section
      class="team-banner"
      :style="{
        '--team-primary':   payload.team.primaryColor,
        '--team-secondary': payload.team.secondaryColor,
      }"
    >
      <div class="banner-bg"></div>
      <div class="banner-content">
        <!-- Left: Logo + name -->
        <div class="banner-left">
          <div class="team-logo-container">
            <div class="logo-holo-ring"></div>
            <img
              v-if="payload.team.logo"
              :src="payload.team.logo"
              class="banner-logo"
              :alt="payload.team.name"
            />
            <div v-else class="banner-logo-placeholder">🏀</div>
          </div>
          <div class="team-meta">
            <div class="team-abbr">{{ payload.team.abbreviation }}</div>
            <h1 class="team-fullname">{{ payload.team.name }}</h1>
            <div class="team-badges">
              <span class="badge badge-conf">{{ payload.stats.conference }}</span>
              <span class="badge badge-rank">RANK #{{ payload.stats.conf_rank }}</span>
              <span class="badge badge-record">{{ payload.stats.record }}</span>
            </div>
          </div>
        </div>

        <!-- Right: Quick stats bar -->
        <div class="banner-right">
          <div class="quick-stat" v-for="(s, i) in quickStats" :key="i">
            <div class="qs-value" :class="s.colorClass">{{ s.value }}</div>
            <div class="qs-label">{{ s.label }}</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Main grid ──────────────────────────────────────── -->
    <div class="main-grid">

      <!-- ① Championship ring + tier ─────────────────── -->
      <div class="panel panel-ring glass-card animate-in" style="--delay:0.1s">
        <div class="panel-header">
          <span class="panel-icon">🎯</span>
          CHAMPIONSHIP ANALYSIS
        </div>
        <ProbabilityRing
          :probability="payload.analysis.championshipProbability"
          :tier="payload.analysis.tier"
          :emoji="payload.analysis.tierEmoji"
        />
        <div class="playoff-bar">
          <div class="playoff-label">
            <span>PLAYOFF ODDS</span>
            <span class="neon-text-cyan">{{ payload.analysis.playoffOdds }}%</span>
          </div>
          <div class="bar-track">
            <div class="bar-fill bar-fill-purple" :style="{ width: payload.analysis.playoffOdds + '%' }"></div>
          </div>
        </div>
        <div class="finals-forecast">
          <span class="mono-tag">FINALS FORECAST →</span>
          <span class="forecast-team">{{ payload.analysis.finalsForecast }}</span>
        </div>
      </div>

      <!-- ② Radar chart ────────────────────────────────── -->
      <div class="panel panel-radar glass-card animate-in" style="--delay:0.2s">
        <div class="panel-header">
          <span class="panel-icon">📡</span>
          PERFORMANCE RADAR
        </div>
        <RadarChart
          :scores="payload.analysis.radarScores"
          :color="payload.team.primaryColor || '#00f5ff'"
        />
        <!-- Radar score pills -->
        <div class="radar-scores">
          <div v-for="(val, key) in payload.analysis.radarScores" :key="key" class="rs-pill">
            <span class="rs-key">{{ radarLabels[key] }}</span>
            <span class="rs-bar">
              <span class="rs-fill" :style="{ width: val + '%', background: scoreColor(val) }"></span>
            </span>
            <span class="rs-val" :style="{ color: scoreColor(val) }">{{ val }}</span>
          </div>
        </div>
      </div>

      <!-- ③ Oracle verdict ─────────────────────────────── -->
      <div class="panel panel-verdict glass-card animate-in" style="--delay:0.3s">
        <div class="panel-header">
          <span class="panel-icon">🔮</span>
          NEURALHOOP VERDICT
        </div>
        <div class="verdict-text">
          <span class="verdict-cursor">▌</span>
          {{ displayVerdict }}
        </div>
        <div class="verdict-divider">
          <div class="divider-line"></div>
          <span class="divider-hex">⬡</span>
          <div class="divider-line"></div>
        </div>
        <div class="path-text">
          <div class="path-label mono-tag">PATH TO CHAMPIONSHIP</div>
          <p class="path-body">{{ payload.analysis.pathToChampionship }}</p>
        </div>
      </div>

      <!-- ④ Strengths & Weaknesses ─────────────────────── -->
      <div class="panel panel-sw glass-card animate-in" style="--delay:0.4s">
        <div class="sw-grid">
          <div class="sw-col">
            <div class="panel-header"><span class="panel-icon">✅</span> STRENGTHS</div>
            <ul class="sw-list">
              <li v-for="(s, i) in payload.analysis.strengths" :key="i" class="sw-item sw-strength">
                <span class="sw-bullet neon-text-green">▶</span>
                {{ s }}
              </li>
            </ul>
          </div>
          <div class="sw-divider"></div>
          <div class="sw-col">
            <div class="panel-header"><span class="panel-icon">⚠️</span> WEAKNESSES</div>
            <ul class="sw-list">
              <li v-for="(w, i) in payload.analysis.weaknesses" :key="i" class="sw-item sw-weakness">
                <span class="sw-bullet neon-text-red">▶</span>
                {{ w }}
              </li>
            </ul>
          </div>
        </div>
      </div>

      <!-- ⑤ Key player + X-Factor ──────────────────────── -->
      <div class="panel panel-key glass-card animate-in" style="--delay:0.5s">
        <div class="panel-header">
          <span class="panel-icon">⭐</span>
          KEY INTELLIGENCE
        </div>
        <div class="key-card">
          <div class="key-label mono-tag">KEY PLAYER</div>
          <div class="key-name neon-text-gold">{{ payload.analysis.keyPlayer }}</div>
          <p class="key-desc">{{ payload.analysis.keyPlayerRole }}</p>
        </div>
        <div class="verdict-divider">
          <div class="divider-line"></div>
          <span class="divider-hex">⬡</span>
          <div class="divider-line"></div>
        </div>
        <div class="key-card">
          <div class="key-label mono-tag">X-FACTOR</div>
          <p class="key-desc xfactor-text">{{ payload.analysis.xFactor }}</p>
        </div>
      </div>

      <!-- ⑥ Live stats grid ───────────────────────────── -->
      <div class="panel panel-stats glass-card animate-in" style="--delay:0.35s">
        <div class="panel-header"><span class="panel-icon">📊</span> LIVE STATISTICS</div>
        <div class="stats-grid">
          <div v-for="s in statCards" :key="s.label" class="stat-card">
            <div class="stat-val" :class="s.colorClass">{{ s.value }}</div>
            <div class="stat-label">{{ s.label }}</div>
          </div>
        </div>
      </div>

      <!-- ⑦ Advanced stats ─────────────────────────────── -->
      <div class="panel panel-advanced glass-card animate-in" style="--delay:0.45s">
        <div class="panel-header"><span class="panel-icon">🧪</span> ADVANCED METRICS</div>
        <div class="adv-grid">
          <div class="adv-item" v-for="m in advancedMetrics" :key="m.label">
            <div class="adv-val" :class="m.colorClass">{{ m.value }}</div>
            <div class="adv-label">{{ m.label }}</div>
          </div>
        </div>
      </div>

      <!-- ⑧ Roster intel ───────────────────────────────── -->
      <div class="panel panel-roster glass-card animate-in" style="--delay:0.5s">
        <div class="panel-header"><span class="panel-icon">👥</span> ROSTER INTEL</div>

        <div v-if="payload.stats.all_stars?.length" class="roster-section">
          <div class="mono-tag">ALL-STARS</div>
          <div class="tag-cloud">
            <span v-for="p in payload.stats.all_stars" :key="p" class="tag tag-gold">⭐ {{ p }}</span>
          </div>
        </div>

        <div v-if="payload.stats.mvp_candidates?.length" class="roster-section">
          <div class="mono-tag">MVP CANDIDATES</div>
          <div class="tag-cloud">
            <span v-for="p in payload.stats.mvp_candidates" :key="p" class="tag tag-purple">👑 {{ p }}</span>
          </div>
        </div>

        <div v-if="payload.stats.key_injuries?.length" class="roster-section">
          <div class="mono-tag">INJURIES</div>
          <div class="tag-cloud">
            <span v-for="p in payload.stats.key_injuries" :key="p" class="tag tag-red">🏥 {{ p }}</span>
          </div>
        </div>

        <div v-if="!payload.stats.key_injuries?.length" class="roster-section">
          <div class="mono-tag">INJURIES</div>
          <span class="tag tag-green">✅ Full squad available</span>
        </div>

        <!-- Recent form -->
        <div class="roster-section">
          <div class="mono-tag">RECENT FORM (LAST 10)</div>
          <div class="form-dots">
            <span
              v-for="(r, i) in formArray"
              :key="i"
              class="form-dot"
              :class="r === 'W' ? 'dot-w' : 'dot-l'"
            >{{ r }}</span>
          </div>
        </div>

        <!-- Season narrative -->
        <div v-if="payload.stats.season_narrative" class="roster-section">
          <div class="mono-tag">SEASON NARRATIVE</div>
          <p class="narrative-text">{{ payload.stats.season_narrative }}</p>
        </div>
      </div>

    </div>

    <!-- Footer ──────────────────────────────────────────── -->
    <footer class="results-footer">
      <div class="hex-divider"><span>// ANALYSIS COMPLETE — NEURALHOOP v2.0</span></div>
      <button class="btn-neon" @click="$emit('back')"><span>← NEW ANALYSIS</span></button>
    </footer>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import ProbabilityRing from '../components/ProbabilityRing.vue'
import RadarChart from '../components/RadarChart.vue'

const props = defineProps({
  payload: { type: Object, required: true },
})
defineEmits(['back'])

/* ── Typewriter verdict ─────────────────────────────────── */
const displayVerdict = ref('')
onMounted(() => {
  const full = props.payload.analysis.verdict || ''
  let i = 0
  const interval = setInterval(() => {
    displayVerdict.value = full.slice(0, ++i)
    if (i >= full.length) clearInterval(interval)
  }, 22)
})

/* ── Computed data ──────────────────────────────────────── */
const s = computed(() => props.payload.stats)
const a = computed(() => props.payload.analysis)

const quickStats = computed(() => [
  { value: s.value.ppg,          label: 'PPG',      colorClass: 'qs-cyan' },
  { value: s.value.oppg,         label: 'OPP PPG',  colorClass: 'qs-red' },
  { value: (s.value.point_diff > 0 ? '+' : '') + s.value.point_diff, label: 'DIFF', colorClass: s.value.point_diff >= 0 ? 'qs-green' : 'qs-red' },
  { value: s.value.win_pct ? (s.value.win_pct * 100).toFixed(1) + '%' : 'N/A', label: 'WIN%', colorClass: 'qs-gold' },
])

const statCards = computed(() => [
  { value: s.value.record,   label: 'RECORD',   colorClass: 'text-cyan' },
  { value: s.value.ppg,      label: 'PPG',      colorClass: 'text-cyan' },
  { value: s.value.oppg,     label: 'OPP PPG',  colorClass: 'text-red' },
  { value: s.value.fg_pct + '%', label: 'FG%',  colorClass: 'text-gold' },
  { value: s.value.three_pct + '%', label: '3P%', colorClass: 'text-gold' },
  { value: s.value.ft_pct + '%', label: 'FT%',   colorClass: 'text-gold' },
  { value: s.value.apg,      label: 'APG',      colorClass: 'text-purple' },
  { value: s.value.rpg,      label: 'RPG',      colorClass: 'text-purple' },
  { value: s.value.spg,      label: 'SPG',      colorClass: 'text-green' },
  { value: s.value.bpg,      label: 'BPG',      colorClass: 'text-green' },
  { value: s.value.tov,      label: 'TOV',      colorClass: 'text-red' },
  { value: s.value.streak,   label: 'STREAK',   colorClass: 'text-cyan' },
])

const advancedMetrics = computed(() => [
  { value: s.value.offensive_rating ?? 'N/A', label: 'OFF RTG',   colorClass: 'text-cyan' },
  { value: s.value.defensive_rating ?? 'N/A', label: 'DEF RTG',   colorClass: 'text-red' },
  { value: s.value.net_rating ?? 'N/A',       label: 'NET RTG',   colorClass: 'text-gold' },
  { value: s.value.pace ?? 'N/A',             label: 'PACE',      colorClass: 'text-purple' },
  { value: s.value.coaching_rating ? s.value.coaching_rating + '/10' : 'N/A', label: 'COACHING', colorClass: 'text-gold' },
  { value: s.value.championship_count ?? 0,   label: 'TITLES',    colorClass: 'text-gold' },
  { value: s.value.last_championship ?? 'Never', label: 'LAST TITLE', colorClass: 'text-cyan' },
  { value: s.value.home_record,               label: 'HOME',      colorClass: 'text-green' },
  { value: s.value.away_record,               label: 'AWAY',      colorClass: 'text-purple' },
  { value: s.value.games_played,              label: 'GP',        colorClass: 'text-dim' },
])

const formArray = computed(() => {
  const f = s.value.recent_form || ''
  return f === 'N/A' ? [] : f.split('')
})

const radarLabels = {
  offense: 'OFF', defense: 'DEF', starPower: 'STAR',
  consistency: 'CON', depth: 'DEPTH', clutch: 'CLUTCH',
}

function scoreColor(val) {
  if (val >= 80) return '#00ff88'
  if (val >= 60) return '#00f5ff'
  if (val >= 40) return '#ffd700'
  return '#ff3366'
}
</script>

<style scoped>
/* ── Layout ─────────────────────────────────────────────── */
.results-view {
  position: relative;
  z-index: 2;
  min-height: 100vh;
  padding-bottom: 80px;
}

/* ── Top bar ────────────────────────────────────────────── */
.results-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 32px;
  border-bottom: 1px solid var(--border-cyan);
  background: rgba(1,8,16,0.7);
  backdrop-filter: blur(20px);
  position: sticky;
  top: 0;
  z-index: 10;
}

.btn-back { padding: 8px 18px; font-size: 0.75rem; }

.header-brand {
  font-family: var(--font-display);
  font-size: 0.9rem;
  font-weight: 700;
  color: var(--neon-cyan);
  letter-spacing: 0.3em;
  display: flex;
  align-items: center;
  gap: 10px;
}

.brand-dot {
  width: 6px; height: 6px;
  border-radius: 50%;
  background: var(--neon-cyan);
  box-shadow: var(--glow-cyan);
  animation: pulse-glow 1.5s ease-in-out infinite;
}

.header-season {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--text-dim);
  letter-spacing: 0.1em;
}

/* ── Team banner ────────────────────────────────────────── */
.team-banner {
  position: relative;
  padding: 40px 40px 32px;
  overflow: hidden;
  border-bottom: 1px solid var(--border-cyan);
}

.banner-bg {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    135deg,
    color-mix(in srgb, var(--team-primary) 15%, transparent) 0%,
    transparent 50%,
    color-mix(in srgb, var(--team-secondary) 8%, transparent) 100%
  );
  z-index: 0;
}

.banner-content {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.banner-left {
  display: flex;
  align-items: center;
  gap: 24px;
}

.team-logo-container {
  position: relative;
  width: 100px;
  height: 100px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.logo-holo-ring {
  position: absolute;
  inset: -8px;
  border-radius: 50%;
  border: 1px solid rgba(0,245,255,0.3);
  animation: spin-slow 6s linear infinite;
  box-shadow: 0 0 20px rgba(0,245,255,0.2);
}

.banner-logo {
  width: 90px;
  height: 90px;
  object-fit: contain;
  filter: drop-shadow(0 0 20px rgba(0,245,255,0.4));
}

.banner-logo-placeholder { font-size: 4rem; }

.team-abbr {
  font-family: var(--font-display);
  font-size: 3rem;
  font-weight: 900;
  color: var(--neon-cyan);
  letter-spacing: 0.1em;
  text-shadow: var(--glow-cyan);
  line-height: 1;
}

.team-fullname {
  font-family: var(--font-body);
  font-size: 1.1rem;
  color: var(--text-secondary);
  font-weight: 500;
  letter-spacing: 0.05em;
  margin-top: 4px;
}

.team-badges {
  display: flex;
  gap: 8px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.badge {
  font-family: var(--font-mono);
  font-size: 0.65rem;
  padding: 4px 10px;
  border-radius: 3px;
  letter-spacing: 0.1em;
}

.badge-conf { background: rgba(0,245,255,0.1); color: var(--neon-cyan); border: 1px solid rgba(0,245,255,0.3); }
.badge-rank { background: rgba(123,47,255,0.1); color: var(--neon-purple); border: 1px solid rgba(123,47,255,0.3); }
.badge-record { background: rgba(255,215,0,0.1); color: var(--neon-gold); border: 1px solid rgba(255,215,0,0.3); }

/* Quick stats */
.banner-right {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
}

.quick-stat { text-align: center; }
.qs-value {
  font-family: var(--font-display);
  font-size: 1.6rem;
  font-weight: 900;
  line-height: 1;
}
.qs-label {
  font-family: var(--font-mono);
  font-size: 0.6rem;
  color: var(--text-dim);
  letter-spacing: 0.15em;
  margin-top: 4px;
}

.qs-cyan   { color: var(--neon-cyan);   text-shadow: var(--glow-cyan); }
.qs-red    { color: var(--neon-red);    text-shadow: 0 0 15px rgba(255,51,102,0.5); }
.qs-green  { color: var(--neon-green);  text-shadow: var(--glow-green); }
.qs-gold   { color: var(--neon-gold);   text-shadow: var(--glow-gold); }

/* ── Main grid ──────────────────────────────────────────── */
.main-grid {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 16px;
  padding: 24px 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.panel {
  padding: 20px 22px;
  border-radius: 12px;
}

/* Panel animations */
.animate-in {
  animation: slide-up 0.5s ease both;
  animation-delay: var(--delay, 0s);
}

.panel-header {
  font-family: var(--font-display);
  font-size: 0.7rem;
  font-weight: 700;
  color: var(--text-secondary);
  letter-spacing: 0.2em;
  margin-bottom: 18px;
  display: flex;
  align-items: center;
  gap: 8px;
  border-bottom: 1px solid var(--border-cyan);
  padding-bottom: 12px;
}

.panel-icon { font-size: 0.9rem; }

/* Grid placement */
.panel-ring    { grid-column: span 4; }
.panel-radar   { grid-column: span 4; }
.panel-verdict { grid-column: span 4; }
.panel-sw      { grid-column: span 4; }
.panel-key     { grid-column: span 4; }
.panel-stats   { grid-column: span 4; }
.panel-advanced{ grid-column: span 6; }
.panel-roster  { grid-column: span 6; }

@media (max-width: 1100px) {
  .panel-ring, .panel-radar, .panel-verdict, .panel-sw, .panel-key, .panel-stats { grid-column: span 6; }
  .panel-advanced, .panel-roster { grid-column: span 12; }
}

@media (max-width: 700px) {
  .panel-ring, .panel-radar, .panel-verdict, .panel-sw, .panel-key, .panel-stats,
  .panel-advanced, .panel-roster { grid-column: span 12; }
  .main-grid { padding: 12px; gap: 12px; }
  .banner-content { flex-direction: column; }
  .results-header { padding: 12px 16px; }
  .team-abbr { font-size: 2rem; }
}

/* ── Ring panel extras ──────────────────────────────────── */
.playoff-bar { margin-top: 16px; }
.playoff-label {
  display: flex;
  justify-content: space-between;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--text-secondary);
  margin-bottom: 6px;
}

.bar-track {
  height: 3px;
  background: rgba(0,245,255,0.08);
  border-radius: 2px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 2px;
  transition: width 1.5s ease;
}

.bar-fill-purple {
  background: linear-gradient(90deg, var(--neon-purple), var(--neon-cyan));
  box-shadow: 0 0 8px rgba(0,245,255,0.4);
}

.finals-forecast {
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.forecast-team {
  font-family: var(--font-body);
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
}

/* ── Radar extras ───────────────────────────────────────── */
.radar-scores {
  margin-top: 16px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.rs-pill {
  display: flex;
  align-items: center;
  gap: 8px;
}

.rs-key {
  font-family: var(--font-mono);
  font-size: 0.65rem;
  color: var(--text-dim);
  width: 46px;
  flex-shrink: 0;
}

.rs-bar {
  flex: 1;
  height: 3px;
  background: rgba(255,255,255,0.06);
  border-radius: 2px;
  overflow: hidden;
}

.rs-fill {
  display: block;
  height: 100%;
  border-radius: 2px;
  transition: width 1s ease;
}

.rs-val {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  font-weight: 700;
  width: 26px;
  text-align: right;
  flex-shrink: 0;
}

/* ── Verdict panel ──────────────────────────────────────── */
.verdict-text {
  font-family: var(--font-body);
  font-size: 0.95rem;
  line-height: 1.75;
  color: var(--text-primary);
  min-height: 100px;
}

.verdict-cursor {
  color: var(--neon-cyan);
  animation: pulse-glow 1s ease-in-out infinite;
}

.verdict-divider {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 16px 0;
}

.divider-line {
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border-cyan), transparent);
}

.divider-hex { color: var(--neon-cyan); font-size: 0.7rem; opacity: 0.5; }

.path-label { margin-bottom: 8px; }
.path-body {
  font-family: var(--font-body);
  font-size: 0.9rem;
  line-height: 1.7;
  color: var(--text-secondary);
}

/* ── SW panel ───────────────────────────────────────────── */
.sw-grid {
  display: flex;
  gap: 24px;
}

.sw-col { flex: 1; }

.sw-divider {
  width: 1px;
  background: linear-gradient(180deg, transparent, var(--border-cyan), transparent);
  flex-shrink: 0;
}

.sw-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.sw-item {
  display: flex;
  gap: 8px;
  font-family: var(--font-body);
  font-size: 0.88rem;
  line-height: 1.4;
}

.sw-bullet { font-size: 0.6rem; flex-shrink: 0; margin-top: 3px; }

/* ── Key intel ──────────────────────────────────────────── */
.key-card { margin-bottom: 4px; }
.key-label { margin-bottom: 6px; }
.key-name {
  font-family: var(--font-display);
  font-size: 1.2rem;
  font-weight: 900;
  letter-spacing: 0.05em;
  margin-bottom: 6px;
}
.key-desc {
  font-family: var(--font-body);
  font-size: 0.88rem;
  color: var(--text-secondary);
  line-height: 1.6;
}
.xfactor-text { color: var(--text-primary); }

/* ── Stats grid ─────────────────────────────────────────── */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
}

.stat-card {
  background: var(--bg-glass);
  border: 1px solid var(--border-cyan);
  border-radius: 8px;
  padding: 12px 10px;
  text-align: center;
  transition: all 0.2s;
}

.stat-card:hover {
  background: rgba(0,245,255,0.06);
  border-color: var(--neon-cyan);
}

.stat-val {
  font-family: var(--font-display);
  font-size: 1.2rem;
  font-weight: 700;
  line-height: 1;
}

.stat-label {
  font-family: var(--font-mono);
  font-size: 0.6rem;
  color: var(--text-dim);
  letter-spacing: 0.1em;
  margin-top: 6px;
}

/* Color utilities */
.text-cyan   { color: var(--neon-cyan); }
.text-red    { color: var(--neon-red); }
.text-gold   { color: var(--neon-gold); }
.text-green  { color: var(--neon-green); }
.text-purple { color: var(--neon-purple); }
.text-dim    { color: var(--text-secondary); }

/* ── Advanced metrics ───────────────────────────────────── */
.adv-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
}

.adv-item {
  text-align: center;
  background: var(--bg-glass);
  border: 1px solid var(--border-cyan);
  border-radius: 8px;
  padding: 14px 8px;
}

.adv-val {
  font-family: var(--font-display);
  font-size: 1.1rem;
  font-weight: 700;
}

.adv-label {
  font-family: var(--font-mono);
  font-size: 0.58rem;
  color: var(--text-dim);
  letter-spacing: 0.1em;
  margin-top: 6px;
}

/* ── Roster ─────────────────────────────────────────────── */
.roster-section { margin-bottom: 16px; }
.mono-tag {
  font-family: var(--font-mono);
  font-size: 0.65rem;
  color: var(--text-dim);
  letter-spacing: 0.2em;
  text-transform: uppercase;
  margin-bottom: 8px;
  display: block;
}

.tag-cloud { display: flex; flex-wrap: wrap; gap: 8px; }

.tag {
  font-family: var(--font-body);
  font-size: 0.82rem;
  font-weight: 600;
  padding: 4px 12px;
  border-radius: 20px;
}

.tag-gold   { background: rgba(255,215,0,0.1); color: var(--neon-gold); border: 1px solid rgba(255,215,0,0.3); }
.tag-purple { background: rgba(123,47,255,0.1); color: var(--neon-purple); border: 1px solid rgba(123,47,255,0.3); }
.tag-red    { background: rgba(255,51,102,0.1); color: var(--neon-red); border: 1px solid rgba(255,51,102,0.3); }
.tag-green  { background: rgba(0,255,136,0.1); color: var(--neon-green); border: 1px solid rgba(0,255,136,0.3); }

.form-dots { display: flex; gap: 6px; flex-wrap: wrap; }

.form-dot {
  width: 30px;
  height: 30px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-display);
  font-size: 0.75rem;
  font-weight: 700;
}

.dot-w { background: rgba(0,255,136,0.15); color: var(--neon-green); border: 1px solid rgba(0,255,136,0.4); }
.dot-l { background: rgba(255,51,102,0.1); color: var(--neon-red); border: 1px solid rgba(255,51,102,0.3); }

.narrative-text {
  font-family: var(--font-body);
  font-size: 0.88rem;
  line-height: 1.7;
  color: var(--text-secondary);
}

/* ── Footer ─────────────────────────────────────────────── */
.results-footer {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
  padding: 40px 24px 20px;
  opacity: 0.7;
}
</style>
