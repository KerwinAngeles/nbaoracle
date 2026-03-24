<template>
  <div class="games-view">

    <!-- Header ─────────────────────────────────────────── -->
    <header class="games-header">
      <button class="btn-neon btn-back" @click="$emit('back')">
        <span>← BACK</span>
      </button>
      <div class="header-center">
        <span class="brand-dot"></span>
        <span class="header-title">GAME PREDICTOR</span>
        <span class="brand-dot"></span>
      </div>
      <div class="header-date">{{ todayLabel }}</div>
    </header>

    <!-- Loading state ───────────────────────────────────── -->
    <div v-if="loading" class="loading-state">
      <div class="load-rings">
        <div class="lr lr1"></div>
        <div class="lr lr2"></div>
        <div class="lr lr3"></div>
        <div class="load-icon">🏀</div>
      </div>
      <p class="load-msg neon-text-cyan">Running Oracle predictions…</p>
      <p class="load-sub">Analyzing {{ gameCount }} matchups with AI</p>
    </div>

    <!-- Error state ─────────────────────────────────────── -->
    <div v-else-if="error" class="error-state">
      <div class="error-icon">⚠</div>
      <p class="neon-text-red">{{ error }}</p>
      <button class="btn-neon" @click="load"><span>RETRY</span></button>
    </div>

    <!-- Results ─────────────────────────────────────────── -->
    <template v-else-if="data">

      <!-- Summary bar ─────────────────────────────────── -->
      <section class="summary-bar glass-card">
        <div class="sum-item">
          <span class="sum-val neon-text-cyan">{{ data.gamesCount }}</span>
          <span class="sum-label">GAMES TODAY</span>
        </div>
        <div class="sum-divider"></div>
        <div class="sum-item">
          <span class="sum-val" :class="data.completedCount ? 'neon-text-green' : 'neon-text-gold'">
            {{ data.completedCount }}
          </span>
          <span class="sum-label">COMPLETED</span>
        </div>
        <div class="sum-divider"></div>
        <div class="sum-item" v-if="data.oracleAccuracy !== null">
          <span class="sum-val" :class="accuracyClass">{{ data.oracleAccuracy }}%</span>
          <span class="sum-label">ORACLE ACCURACY</span>
        </div>
        <div class="sum-divider" v-if="data.oracleAccuracy !== null"></div>
        <div class="sum-item" v-if="data.oracleAccuracy !== null">
          <span class="sum-val neon-text-gold">{{ data.oracleCorrect }}/{{ data.completedCount }}</span>
          <span class="sum-label">CORRECT PICKS</span>
        </div>
      </section>

      <!-- Games grid ──────────────────────────────────── -->
      <div class="games-grid">
        <div
          v-for="(game, idx) in data.games"
          :key="game.gameId"
          class="game-card glass-card animate-in"
          :style="{ '--delay': idx * 0.08 + 's', '--home-color': game.home.primaryColor, '--away-color': game.away.primaryColor }"
        >
          <!-- Card header: status + venue -->
          <div class="card-top">
            <div class="status-badge" :class="statusClass(game.status)">
              <span class="status-dot"></span>
              {{ game.shortDetail }}
            </div>
            <div class="venue-label">📍 {{ game.venue }}</div>
          </div>

          <!-- Teams matchup ──────────────────────────── -->
          <div class="matchup">
            <!-- Away team -->
            <div class="team-side team-away" :class="{ winner: isWinner(game, 'away') }">
              <img v-if="game.away.logo" :src="game.away.logo" :alt="game.away.name" class="team-logo" />
              <div class="team-abbr">{{ game.away.abbreviation }}</div>
              <div class="team-record">{{ game.away.record }}</div>
              <!-- Actual score if final -->
              <div v-if="game.actualResult" class="actual-score" :class="{ 'score-win': game.away.winner, 'score-loss': !game.away.winner }">
                {{ game.actualResult.awayScore }}
              </div>
            </div>

            <!-- VS + predicted scores -->
            <div class="vs-center">
              <div class="vs-predicted">
                <div class="pred-score">
                  <span class="pred-num" :class="game.prediction.winnerAbbr === game.away.abbreviation ? 'pred-win' : 'pred-loss'">
                    {{ game.prediction.awayScore }}
                  </span>
                  <span class="pred-sep">—</span>
                  <span class="pred-num" :class="game.prediction.winnerAbbr === game.home.abbreviation ? 'pred-win' : 'pred-loss'">
                    {{ game.prediction.homeScore }}
                  </span>
                </div>
                <div class="pred-label">PREDICTION</div>
              </div>
            </div>

            <!-- Home team -->
            <div class="team-side team-home" :class="{ winner: isWinner(game, 'home') }">
              <img v-if="game.home.logo" :src="game.home.logo" :alt="game.home.name" class="team-logo" />
              <div class="team-abbr">{{ game.home.abbreviation }}</div>
              <div class="team-record">{{ game.home.record }}</div>
              <!-- Actual score if final -->
              <div v-if="game.actualResult" class="actual-score" :class="{ 'score-win': game.home.winner, 'score-loss': !game.home.winner }">
                {{ game.actualResult.homeScore }}
              </div>
            </div>
          </div>

          <!-- Win probability bar ───────────────────── -->
          <div class="prob-bar-section">
            <div class="prob-labels">
              <span class="prob-team">{{ game.away.abbreviation }}</span>
              <span class="prob-pct" style="color: var(--away-color)">
                {{ 100 - game.prediction.homeWinProbability }}%
              </span>
              <span class="prob-mid">WIN PROBABILITY</span>
              <span class="prob-pct" style="color: var(--home-color)">
                {{ game.prediction.homeWinProbability }}%
              </span>
              <span class="prob-team">{{ game.home.abbreviation }}</span>
            </div>
            <div class="prob-track">
              <div
                class="prob-fill-away"
                :style="{
                  width: (100 - game.prediction.homeWinProbability) + '%',
                  background: game.away.primaryColor,
                  opacity: 0.8
                }"
              ></div>
              <div
                class="prob-fill-home"
                :style="{
                  width: game.prediction.homeWinProbability + '%',
                  background: game.home.primaryColor,
                  opacity: 0.8
                }"
              ></div>
            </div>
          </div>

          <!-- Prediction details ────────────────────── -->
          <div class="pred-details">
            <!-- Confidence + pace -->
            <div class="detail-row">
              <div class="detail-chip" :class="confidenceClass(game.prediction.confidence)">
                ◈ {{ game.prediction.confidence }} CONFIDENCE
              </div>
              <div class="detail-chip chip-neutral">
                ⚡ {{ game.prediction.pacePrediction?.toUpperCase() }}
              </div>
              <div class="detail-chip chip-total">
                Σ {{ game.prediction.predictedTotal }} PTS
              </div>
            </div>

            <!-- Oracle verdict banner ─────────────── -->
            <div v-if="game.actualResult" class="oracle-verdict" :class="game.actualResult.oracleCorrect ? 'verdict-correct' : 'verdict-wrong'">
              <span class="verdict-icon">{{ game.actualResult.oracleCorrect ? '✓' : '✗' }}</span>
              <span class="verdict-text">
                {{ game.actualResult.oracleCorrect ? 'ORACLE CORRECT' : 'ORACLE MISSED' }}
                — Actual margin: {{ game.actualResult.actualMargin }} pts
                (predicted {{ game.prediction.pointSpread }})
              </span>
            </div>

            <!-- Key matchup ───────────────────────── -->
            <div class="key-matchup">
              <span class="km-label">⚔ KEY MATCHUP</span>
              <span class="km-text">{{ game.prediction.keyMatchup }}</span>
            </div>

            <!-- Factors ──────────────────────────── -->
            <div class="factors">
              <span v-for="f in game.prediction.factors" :key="f" class="factor-tag">
                {{ f }}
              </span>
            </div>

            <!-- Narrative ────────────────────────── -->
            <p class="game-narrative">{{ game.prediction.narrative }}</p>

            <!-- X-Factor ─────────────────────────── -->
            <div class="xfactor-row" v-if="game.prediction.xFactor && game.prediction.xFactor !== 'N/A'">
              <span class="xf-label">⚡ X-FACTOR</span>
              <span class="xf-text">{{ game.prediction.xFactor }}</span>
            </div>
          </div>

        </div>
      </div>

    </template>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

defineEmits(['back'])

const loading   = ref(true)
const error     = ref('')
const data      = ref(null)
const gameCount = ref(0)

const todayLabel = computed(() => {
  return new Date().toLocaleDateString('en-US', {
    weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
  }).toUpperCase()
})

const accuracyClass = computed(() => {
  if (!data.value) return ''
  const a = data.value.oracleAccuracy
  if (a >= 70) return 'neon-text-green'
  if (a >= 50) return 'neon-text-gold'
  return 'neon-text-red'
})

function statusClass(status) {
  if (status === 'STATUS_FINAL')       return 'status-final'
  if (status === 'STATUS_IN_PROGRESS') return 'status-live'
  return 'status-scheduled'
}

function confidenceClass(conf) {
  if (conf === 'HIGH')   return 'chip-high'
  if (conf === 'MEDIUM') return 'chip-medium'
  return 'chip-low'
}

function isWinner(game, side) {
  if (!game.actualResult) return false
  const abbr = game[side].abbreviation
  return game.actualResult.winnerAbbr === abbr
}

async function load() {
  loading.value = true
  error.value   = ''
  data.value    = null

  try {
    const res = await fetch('/games/today')
    if (!res.ok) {
      const e = await res.json()
      throw new Error(e.detail || 'Failed to load games')
    }
    data.value    = await res.json()
    gameCount.value = data.value.gamesCount
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
/* ── Layout ─────────────────────────────────────────────── */
.games-view {
  position: relative;
  z-index: 2;
  min-height: 100vh;
  padding-bottom: 80px;
}

/* ── Header ─────────────────────────────────────────────── */
.games-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 32px;
  border-bottom: 1px solid var(--border-cyan);
  background: rgba(1,8,16,0.8);
  backdrop-filter: blur(20px);
  position: sticky;
  top: 0;
  z-index: 10;
}

.btn-back { padding: 8px 18px; font-size: 0.75rem; }

.header-center {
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
  width: 6px; height: 6px; border-radius: 50%;
  background: var(--neon-cyan); box-shadow: var(--glow-cyan);
  animation: pulse-glow 1.5s ease-in-out infinite;
}
.header-title { letter-spacing: 0.25em; }
.header-date {
  font-family: var(--font-mono);
  font-size: 0.65rem;
  color: var(--text-dim);
  letter-spacing: 0.08em;
}

/* ── Loading ────────────────────────────────────────────── */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24px;
  padding: 100px 20px;
}
.load-rings {
  position: relative;
  width: 120px; height: 120px;
  display: flex; align-items: center; justify-content: center;
}
.lr {
  position: absolute;
  border-radius: 50%;
  border: 2px solid transparent;
}
.lr1 { width: 120px; height: 120px; border-top-color: var(--neon-cyan); animation: spin-slow 1.5s linear infinite; }
.lr2 { width: 85px; height: 85px; border-right-color: var(--neon-purple); animation: spin-reverse 1s linear infinite; }
.lr3 { width: 55px; height: 55px; border-bottom-color: var(--neon-gold); animation: spin-slow 0.75s linear infinite; }
.load-icon { font-size: 1.6rem; filter: drop-shadow(0 0 8px rgba(0,245,255,0.8)); }
.load-msg { font-family: var(--font-display); font-size: 1.1rem; font-weight: 700; letter-spacing: 0.1em; }
.load-sub { font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-dim); }

/* ── Error ──────────────────────────────────────────────── */
.error-state {
  display: flex; flex-direction: column; align-items: center; gap: 20px; padding: 80px 20px;
}
.error-icon { font-size: 3rem; }

/* ── Summary bar ────────────────────────────────────────── */
.summary-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0;
  margin: 24px auto;
  max-width: 700px;
  padding: 20px 40px;
}
.sum-item { text-align: center; padding: 0 32px; }
.sum-val {
  font-family: var(--font-display);
  font-size: 2rem;
  font-weight: 900;
  display: block;
  line-height: 1;
}
.sum-label {
  font-family: var(--font-mono);
  font-size: 0.6rem;
  color: var(--text-dim);
  letter-spacing: 0.2em;
  margin-top: 6px;
  display: block;
}
.sum-divider {
  width: 1px;
  height: 50px;
  background: linear-gradient(180deg, transparent, var(--border-cyan), transparent);
}

/* ── Games grid ─────────────────────────────────────────── */
.games-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(520px, 1fr));
  gap: 20px;
  padding: 8px 24px 40px;
  max-width: 1400px;
  margin: 0 auto;
}

.game-card {
  padding: 20px;
  border-radius: 14px;
  animation: slide-up 0.5s ease both;
  animation-delay: var(--delay, 0s);
  transition: transform 0.2s, box-shadow 0.2s;
}
.game-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 40px rgba(0,245,255,0.1);
}

/* ── Card top ───────────────────────────────────────────── */
.card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}
.status-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  font-family: var(--font-mono);
  font-size: 0.65rem;
  letter-spacing: 0.15em;
  padding: 4px 10px;
  border-radius: 3px;
}
.status-dot {
  width: 6px; height: 6px; border-radius: 50%;
}
.status-final    { background: rgba(0,255,136,0.1); color: var(--neon-green); }
.status-final .status-dot { background: var(--neon-green); }
.status-live     { background: rgba(255,51,102,0.1); color: var(--neon-red); }
.status-live .status-dot { background: var(--neon-red); animation: pulse-glow 0.8s ease-in-out infinite; }
.status-scheduled { background: rgba(0,245,255,0.08); color: var(--neon-cyan); }
.status-scheduled .status-dot { background: var(--neon-cyan); opacity: 0.5; }

.venue-label {
  font-family: var(--font-mono);
  font-size: 0.62rem;
  color: var(--text-dim);
}

/* ── Matchup ────────────────────────────────────────────── */
.matchup {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 0;
  border-top: 1px solid var(--border-cyan);
  border-bottom: 1px solid var(--border-cyan);
  margin-bottom: 14px;
  gap: 8px;
}

.team-side {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  flex: 1;
  opacity: 0.7;
  transition: opacity 0.3s;
}
.team-side.winner { opacity: 1; }

.team-logo {
  width: 56px; height: 56px;
  object-fit: contain;
  filter: drop-shadow(0 0 8px rgba(0,245,255,0.2));
  transition: filter 0.3s;
}
.winner .team-logo { filter: drop-shadow(0 0 16px rgba(0,255,136,0.5)); }

.team-abbr {
  font-family: var(--font-display);
  font-size: 1.2rem;
  font-weight: 900;
  color: var(--text-primary);
}
.winner .team-abbr { color: var(--neon-green); text-shadow: var(--glow-green); }

.team-record {
  font-family: var(--font-mono);
  font-size: 0.65rem;
  color: var(--text-dim);
}

.actual-score {
  font-family: var(--font-display);
  font-size: 1.8rem;
  font-weight: 900;
  margin-top: 4px;
}
.score-win  { color: var(--neon-green); text-shadow: var(--glow-green); }
.score-loss { color: var(--text-secondary); }

.vs-center {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  min-width: 110px;
}

.vs-predicted { text-align: center; }
.pred-score {
  display: flex;
  align-items: center;
  gap: 6px;
}
.pred-num {
  font-family: var(--font-display);
  font-size: 1.4rem;
  font-weight: 700;
}
.pred-win  { color: var(--neon-cyan); }
.pred-loss { color: var(--text-dim); }
.pred-sep  { color: var(--border-cyan); font-size: 1rem; }
.pred-label {
  font-family: var(--font-mono);
  font-size: 0.55rem;
  color: var(--text-dim);
  letter-spacing: 0.15em;
  margin-top: 2px;
}

/* ── Win probability bar ────────────────────────────────── */
.prob-bar-section { margin-bottom: 14px; }
.prob-labels {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: var(--font-mono);
  font-size: 0.65rem;
  margin-bottom: 6px;
}
.prob-team  { color: var(--text-secondary); }
.prob-pct   { font-weight: 700; }
.prob-mid   { color: var(--text-dim); font-size: 0.58rem; letter-spacing: 0.1em; }

.prob-track {
  display: flex;
  height: 6px;
  border-radius: 3px;
  overflow: hidden;
  background: rgba(255,255,255,0.04);
}
.prob-fill-away, .prob-fill-home {
  height: 100%;
  transition: width 1s ease;
}
.prob-fill-away { border-radius: 3px 0 0 3px; }
.prob-fill-home { border-radius: 0 3px 3px 0; }

/* ── Prediction details ─────────────────────────────────── */
.pred-details { display: flex; flex-direction: column; gap: 10px; }

.detail-row { display: flex; gap: 8px; flex-wrap: wrap; }

.detail-chip {
  font-family: var(--font-mono);
  font-size: 0.62rem;
  letter-spacing: 0.1em;
  padding: 4px 10px;
  border-radius: 3px;
}
.chip-high    { background: rgba(0,255,136,0.1); color: var(--neon-green); border: 1px solid rgba(0,255,136,0.3); }
.chip-medium  { background: rgba(255,215,0,0.1); color: var(--neon-gold); border: 1px solid rgba(255,215,0,0.3); }
.chip-low     { background: rgba(255,51,102,0.1); color: var(--neon-red); border: 1px solid rgba(255,51,102,0.3); }
.chip-neutral { background: rgba(0,245,255,0.06); color: var(--text-secondary); border: 1px solid var(--border-cyan); }
.chip-total   { background: rgba(123,47,255,0.1); color: var(--neon-purple); border: 1px solid rgba(123,47,255,0.3); }

/* Oracle verdict banner */
.oracle-verdict {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 14px;
  border-radius: 6px;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  letter-spacing: 0.08em;
}
.verdict-correct { background: rgba(0,255,136,0.08); border: 1px solid rgba(0,255,136,0.3); color: var(--neon-green); }
.verdict-wrong   { background: rgba(255,51,102,0.06); border: 1px solid rgba(255,51,102,0.25); color: var(--neon-red); }
.verdict-icon { font-size: 1rem; font-weight: 700; }

/* Key matchup */
.key-matchup {
  display: flex;
  gap: 8px;
  align-items: flex-start;
}
.km-label {
  font-family: var(--font-mono);
  font-size: 0.62rem;
  color: var(--neon-gold);
  white-space: nowrap;
  margin-top: 1px;
  flex-shrink: 0;
}
.km-text {
  font-family: var(--font-body);
  font-size: 0.85rem;
  color: var(--text-secondary);
}

/* Factors */
.factors { display: flex; flex-wrap: wrap; gap: 6px; }
.factor-tag {
  font-family: var(--font-mono);
  font-size: 0.62rem;
  padding: 3px 10px;
  border-radius: 12px;
  background: rgba(0,245,255,0.05);
  color: var(--neon-cyan);
  border: 1px solid rgba(0,245,255,0.2);
}

/* Narrative */
.game-narrative {
  font-family: var(--font-body);
  font-size: 0.875rem;
  line-height: 1.7;
  color: var(--text-secondary);
}

/* X-Factor */
.xfactor-row {
  display: flex;
  gap: 8px;
  align-items: flex-start;
  padding: 8px 12px;
  background: rgba(123,47,255,0.06);
  border: 1px solid rgba(123,47,255,0.2);
  border-radius: 6px;
}
.xf-label {
  font-family: var(--font-mono);
  font-size: 0.62rem;
  color: var(--neon-purple);
  white-space: nowrap;
  flex-shrink: 0;
  margin-top: 1px;
}
.xf-text {
  font-family: var(--font-body);
  font-size: 0.85rem;
  color: var(--text-secondary);
}

@media (max-width: 700px) {
  .games-grid { grid-template-columns: 1fr; padding: 8px 12px; }
  .summary-bar { padding: 16px 20px; gap: 0; }
  .sum-item { padding: 0 16px; }
  .games-header { padding: 12px 16px; }
}
</style>
