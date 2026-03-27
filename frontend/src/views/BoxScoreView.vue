<template>
  <div class="boxscore-view">

    <!-- Header -->
    <header class="bs-header">
      <button class="btn-neon btn-back" @click="$emit('back')">
        <span>← BACK</span>
      </button>
      <div class="header-center">
        <span class="brand-dot"></span>
        <span class="header-title">PULSE — LIVE BOX SCORES</span>
        <span class="brand-dot"></span>
      </div>
      <div class="header-date">{{ dateLabel }}</div>
    </header>

    <!-- Date Picker ───────────────────────────────────────── -->
    <section class="date-nav glass-card">
      <button class="date-arrow" @click="shiftDate(-1)" title="Previous day">‹</button>

      <div class="date-center">
        <div class="quick-dates">
          <button
            v-for="qd in quickDates"
            :key="qd.value"
            class="quick-btn"
            :class="{ active: selectedDate === qd.value }"
            @click="selectDate(qd.value)"
          >{{ qd.label }}</button>
        </div>
        <div class="date-input-row">
          <span class="cal-icon">📅</span>
          <input
            type="date"
            class="date-input"
            :value="selectedDateForInput"
            :max="todayStr"
            @change="onDateInputChange"
          />
          <span class="date-display">{{ dateLabel }}</span>
        </div>
      </div>

      <button class="date-arrow" @click="shiftDate(1)" :disabled="selectedDate === todayEspn" title="Next day">›</button>
    </section>

    <!-- Loading -->
    <div v-if="loading" class="loading-state">
      <div class="load-rings">
        <div class="lr lr1"></div><div class="lr lr2"></div><div class="lr lr3"></div>
        <div class="load-icon">📊</div>
      </div>
      <p class="load-msg neon-text-cyan">Loading box scores…</p>
      <p class="load-sub">Fetching player stats from ESPN</p>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="error-state">
      <div class="error-icon">⚠</div>
      <p class="neon-text-red">{{ error }}</p>
      <button class="btn-neon" @click="load"><span>RETRY</span></button>
    </div>

    <template v-else-if="data">

      <!-- Summary bar -->
      <section class="summary-bar glass-card">
        <div class="sum-item">
          <span class="sum-val neon-text-cyan">{{ data.gamesCount }}</span>
          <span class="sum-label">GAMES</span>
        </div>
        <div class="sum-divider"></div>
        <div class="sum-item">
          <span class="sum-val neon-text-green">{{ data.completedCount }}</span>
          <span class="sum-label">FINAL</span>
        </div>
        <div class="sum-divider"></div>
        <div class="sum-item">
          <span class="sum-val neon-text-gold" :class="{ pulse: data.inProgressCount > 0 }">
            {{ data.inProgressCount }}
          </span>
          <span class="sum-label">LIVE NOW</span>
        </div>
        <div class="sum-divider"></div>
        <div class="sum-item">
          <span class="sum-val" style="color:#888">{{ data.scheduledCount }}</span>
          <span class="sum-label">UPCOMING</span>
        </div>
      </section>

      <!-- Top Performers -->
      <section v-if="data.topPerformers && data.topPerformers.length" class="top-performers glass-card">
        <div class="section-title">
          <span class="title-icon">🔥</span> TOP PERFORMERS
        </div>
        <div class="performers-row">
          <div
            v-for="(p, idx) in data.topPerformers"
            :key="p.id + idx"
            class="performer-card"
            :style="{ '--team-color': p.teamColor }"
          >
            <div class="performer-rank">#{{ idx + 1 }}</div>
            <img v-if="p.headshot" :src="p.headshot" class="performer-img" :alt="p.name" />
            <div v-else class="performer-img-placeholder">{{ p.name.charAt(0) }}</div>
            <div class="performer-info">
              <div class="performer-name">{{ p.shortName }}</div>
              <div class="performer-team">{{ p.teamAbbr }}</div>
              <div v-if="p.badge" class="performer-badge" :class="'badge-' + p.badge.toLowerCase().replace('-','')">
                {{ p.badge }}
              </div>
            </div>
            <div class="performer-stats">
              <div class="pstat"><span class="pstat-val neon-text-cyan">{{ p.pts }}</span><span class="pstat-lbl">PTS</span></div>
              <div class="pstat"><span class="pstat-val">{{ p.reb }}</span><span class="pstat-lbl">REB</span></div>
              <div class="pstat"><span class="pstat-val">{{ p.ast }}</span><span class="pstat-lbl">AST</span></div>
            </div>
          </div>
        </div>
      </section>

      <!-- Games list -->
      <div class="games-list">
        <div
          v-for="(game, idx) in data.games"
          :key="game.gameId"
          class="game-block glass-card animate-in"
          :style="{ '--delay': idx * 0.07 + 's' }"
        >
          <!-- Game header: score -->
          <div class="game-header" @click="toggleGame(game.gameId)">
            <div class="game-status-badge" :class="statusClass(game.status)">
              <span class="status-dot"></span>
              {{ game.shortDetail }}
            </div>

            <div class="matchup-row">
              <!-- Away team -->
              <div class="team-side away-side" :class="{ winner: game.away.winner }">
                <img v-if="game.away.logo" :src="game.away.logo" class="team-logo" :alt="game.away.name" />
                <div class="team-info">
                  <span class="team-abbr">{{ game.away.abbreviation }}</span>
                  <span class="team-record">{{ game.away.record }}</span>
                </div>
                <span class="team-score" :class="{ 'score-winner': game.away.winner }">
                  {{ game.away.score ?? '-' }}
                </span>
              </div>

              <!-- Quarter scores -->
              <div v-if="game.awayQuarters.length" class="quarters-block">
                <div class="q-row q-header">
                  <span v-for="(_, qi) in game.awayQuarters" :key="qi" class="q-cell">
                    {{ qi < 4 ? 'Q' + (qi + 1) : 'OT' }}
                  </span>
                  <span class="q-cell q-final">T</span>
                </div>
                <div class="q-row">
                  <span v-for="(q, qi) in game.awayQuarters" :key="qi" class="q-cell">{{ q }}</span>
                  <span class="q-cell q-final">{{ game.away.score }}</span>
                </div>
                <div class="q-row">
                  <span v-for="(q, qi) in game.homeQuarters" :key="qi" class="q-cell">{{ q }}</span>
                  <span class="q-cell q-final">{{ game.home.score }}</span>
                </div>
              </div>
              <div v-else class="vs-separator">VS</div>

              <!-- Home team -->
              <div class="team-side home-side" :class="{ winner: game.home.winner }">
                <span class="team-score" :class="{ 'score-winner': game.home.winner }">
                  {{ game.home.score ?? '-' }}
                </span>
                <div class="team-info team-info-right">
                  <span class="team-abbr">{{ game.home.abbreviation }}</span>
                  <span class="team-record">{{ game.home.record }}</span>
                </div>
                <img v-if="game.home.logo" :src="game.home.logo" class="team-logo" :alt="game.home.name" />
              </div>
            </div>

            <div class="venue-row">
              <span class="venue-label">📍 {{ game.venue }}</span>
              <span v-if="game.playerStats && game.playerStats.length" class="expand-hint">
                {{ expandedGames.has(game.gameId) ? '▲ HIDE BOX SCORE' : '▼ BOX SCORE' }}
              </span>
            </div>
          </div>

          <!-- Box Score (expandable) -->
          <Transition name="slide-down">
            <div v-if="expandedGames.has(game.gameId) && game.playerStats && game.playerStats.length" class="box-score">
              <div
                v-for="teamStats in game.playerStats"
                :key="teamStats.abbreviation"
                class="team-box"
              >
                <div class="team-box-header">
                  <img v-if="teamStats.logo" :src="teamStats.logo" class="box-team-logo" />
                  <span class="box-team-name">{{ teamStats.team }}</span>
                </div>

                <div class="stats-table-wrapper">
                  <table class="stats-table">
                    <thead>
                      <tr>
                        <th class="col-player">PLAYER</th>
                        <th>MIN</th>
                        <th>PTS</th>
                        <th>REB</th>
                        <th>AST</th>
                        <th>STL</th>
                        <th>BLK</th>
                        <th>FG</th>
                        <th>3PT</th>
                        <th>FT</th>
                        <th>TO</th>
                        <th>+/-</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr
                        v-for="player in teamStats.players"
                        :key="player.id"
                        :class="{
                          'starter-row': player.starter,
                          'dnp-row': player.didNotPlay,
                          'hot-row': player.pts >= 30,
                          'good-row': player.pts >= 20 && player.pts < 30,
                        }"
                      >
                        <td class="col-player">
                          <div class="player-cell">
                            <img v-if="player.headshot" :src="player.headshot" class="player-thumb" />
                            <div v-else class="player-thumb-placeholder">{{ player.name.charAt(0) }}</div>
                            <div class="player-cell-info">
                              <span class="player-short-name">{{ player.shortName }}</span>
                              <span class="player-pos">{{ player.position }}</span>
                            </div>
                            <span v-if="player.badge" class="inline-badge" :class="'badge-' + player.badge.toLowerCase().replace('-','')">
                              {{ player.badge }}
                            </span>
                          </div>
                        </td>
                        <template v-if="!player.didNotPlay">
                          <td>{{ player.mins }}</td>
                          <td class="pts-cell" :class="{ 'elite-pts': player.pts >= 30, 'hot-pts': player.pts >= 20 }">
                            {{ player.pts }}
                          </td>
                          <td>{{ player.reb }}</td>
                          <td>{{ player.ast }}</td>
                          <td>{{ player.stl }}</td>
                          <td>{{ player.blk }}</td>
                          <td>{{ player.fg.made }}-{{ player.fg.att }}
                            <span class="pct-text">({{ player.fg.pct }}%)</span>
                          </td>
                          <td>{{ player.threePoint.made }}-{{ player.threePoint.att }}</td>
                          <td>{{ player.ft.made }}-{{ player.ft.att }}</td>
                          <td>{{ player.to }}</td>
                          <td :class="{ 'plus-pm': player.plusMinus > 0, 'minus-pm': player.plusMinus < 0 }">
                            {{ player.plusMinus > 0 ? '+' : '' }}{{ player.plusMinus }}
                          </td>
                        </template>
                        <template v-else>
                          <td colspan="11" class="dnp-reason">DNP — {{ player.reason || 'Did Not Play' }}</td>
                        </template>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </Transition>

        </div>
      </div>

    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const emit = defineEmits(['back'])

const loading = ref(true)
const error   = ref(null)
const data    = ref(null)
const expandedGames = ref(new Set())

/* ── Date helpers ──────────────────────────────────────── */
function toEspn(date) {
  // date: JS Date → "YYYYMMDD"
  const y = date.getFullYear()
  const m = String(date.getMonth() + 1).padStart(2, '0')
  const d = String(date.getDate()).padStart(2, '0')
  return `${y}${m}${d}`
}

function toInputStr(espn) {
  // "YYYYMMDD" → "YYYY-MM-DD"
  return `${espn.slice(0,4)}-${espn.slice(4,6)}-${espn.slice(6,8)}`
}

function espnToDate(espn) {
  return new Date(`${espn.slice(0,4)}-${espn.slice(4,6)}-${espn.slice(6,8)}T12:00:00`)
}

const todayEspn = toEspn(new Date())
const todayStr  = toInputStr(todayEspn)

// Yesterday
const yesterdayDate = new Date(); yesterdayDate.setDate(yesterdayDate.getDate() - 1)
const yesterdayEspn = toEspn(yesterdayDate)

// Build last-7-days quick buttons
const quickDates = computed(() => {
  const items = []
  for (let i = 0; i < 7; i++) {
    const d = new Date()
    d.setDate(d.getDate() - i)
    const espn = toEspn(d)
    let label
    if (i === 0)      label = 'Today'
    else if (i === 1) label = 'Yesterday'
    else              label = d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })
    items.push({ label, value: espn })
  }
  return items
})

const selectedDate = ref(todayEspn)

const selectedDateForInput = computed(() => toInputStr(selectedDate.value))

const dateLabel = computed(() => {
  const d = selectedDate.value
  const dt = espnToDate(d)
  const today   = toEspn(new Date())
  const yest    = toEspn(yesterdayDate)
  if (d === today) return 'Today · ' + dt.toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })
  if (d === yest)  return 'Yesterday · ' + dt.toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })
  return dt.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' })
})

function selectDate(espn) {
  if (espn === selectedDate.value) return
  selectedDate.value = espn
  load()
}

function shiftDate(delta) {
  const d = espnToDate(selectedDate.value)
  d.setDate(d.getDate() + delta)
  const next = toEspn(d)
  if (next > todayEspn) return
  selectedDate.value = next
  load()
}

function onDateInputChange(e) {
  if (!e.target.value) return
  const espn = e.target.value.replace(/-/g, '')
  if (espn > todayEspn) return
  selectedDate.value = espn
  load()
}

/* ── Status ────────────────────────────────────────────── */
function statusClass(status) {
  if (status === 'STATUS_FINAL')       return 'status-final'
  if (status === 'STATUS_IN_PROGRESS') return 'status-live'
  return 'status-scheduled'
}

function toggleGame(gameId) {
  if (expandedGames.value.has(gameId)) {
    expandedGames.value.delete(gameId)
  } else {
    expandedGames.value.add(gameId)
  }
  expandedGames.value = new Set(expandedGames.value)
}

/* ── Fetch ─────────────────────────────────────────────── */
async function load() {
  loading.value = true
  error.value   = null
  expandedGames.value = new Set()
  try {
    const url = `/games/results?date=${selectedDate.value}`
    const res = await fetch(url)
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    data.value = await res.json()
    // Auto-expand all completed + in-progress games
    data.value.games.forEach(g => {
      if (g.status === 'STATUS_FINAL' || g.status === 'STATUS_IN_PROGRESS') {
        expandedGames.value.add(g.gameId)
      }
    })
    expandedGames.value = new Set(expandedGames.value)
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
.boxscore-view {
  position: relative;
  z-index: 10;
  min-height: 100vh;
  padding: 0 1rem 4rem;
  max-width: 1100px;
  margin: 0 auto;
}

/* ── Header ─────────────────────────────────────────────── */
.bs-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.2rem 0;
  margin-bottom: 1.5rem;
  border-bottom: 1px solid rgba(0,245,255,.15);
}
.header-center {
  display: flex;
  align-items: center;
  gap: .6rem;
  font-size: .85rem;
  letter-spacing: .18em;
  color: #00f5ff;
  font-weight: 700;
}
.brand-dot {
  width: 6px; height: 6px;
  border-radius: 50%;
  background: #00f5ff;
  box-shadow: 0 0 8px #00f5ff;
}
.header-date {
  font-size: .75rem;
  color: #888;
  letter-spacing: .08em;
}

/* ── Date Nav ───────────────────────────────────────────── */
.date-nav {
  display: flex;
  align-items: center;
  gap: .8rem;
  padding: .9rem 1.2rem;
  margin-bottom: 1.2rem;
}
.date-arrow {
  background: rgba(0,245,255,.06);
  border: 1px solid rgba(0,245,255,.2);
  color: #00f5ff;
  font-size: 1.5rem;
  width: 36px; height: 36px;
  border-radius: 8px;
  cursor: pointer;
  display: flex; align-items: center; justify-content: center;
  transition: all .2s;
  flex-shrink: 0;
  line-height: 1;
}
.date-arrow:hover:not(:disabled) { background: rgba(0,245,255,.15); box-shadow: 0 0 10px rgba(0,245,255,.2); }
.date-arrow:disabled { opacity: .25; cursor: not-allowed; }

.date-center {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: .5rem;
}
.quick-dates {
  display: flex;
  gap: .4rem;
  flex-wrap: wrap;
  justify-content: center;
}
.quick-btn {
  background: rgba(255,255,255,.04);
  border: 1px solid rgba(255,255,255,.1);
  color: #888;
  font-size: .65rem;
  letter-spacing: .1em;
  padding: .3rem .7rem;
  border-radius: 20px;
  cursor: pointer;
  transition: all .2s;
  white-space: nowrap;
}
.quick-btn:hover { border-color: rgba(0,245,255,.4); color: #00f5ff; }
.quick-btn.active {
  background: rgba(0,245,255,.12);
  border-color: rgba(0,245,255,.5);
  color: #00f5ff;
  font-weight: 700;
}
.date-input-row {
  display: flex;
  align-items: center;
  gap: .5rem;
}
.cal-icon { font-size: .9rem; }
.date-input {
  background: rgba(0,0,0,.3);
  border: 1px solid rgba(255,255,255,.1);
  color: #888;
  font-size: .72rem;
  padding: .3rem .6rem;
  border-radius: 6px;
  cursor: pointer;
  outline: none;
  transition: border-color .2s;
  color-scheme: dark;
}
.date-input:focus, .date-input:hover { border-color: rgba(0,245,255,.4); color: #e0e0e0; }
.date-display {
  font-size: .7rem;
  color: #666;
  letter-spacing: .06em;
}

/* ── Loading ─────────────────────────────────────────────── */
.loading-state { text-align: center; padding: 5rem 1rem; }
.load-rings { position: relative; width: 90px; height: 90px; margin: 0 auto 2rem; }
.lr {
  position: absolute; border-radius: 50%; border: 2px solid transparent;
  top: 50%; left: 50%; transform: translate(-50%, -50%);
  animation: spin 1.5s linear infinite;
}
.lr1 { width: 80px; height: 80px; border-top-color: #00f5ff; }
.lr2 { width: 60px; height: 60px; border-top-color: #f5a623; animation-direction: reverse; animation-duration: 1.2s; }
.lr3 { width: 40px; height: 40px; border-top-color: #4ade80; animation-duration: 0.9s; }
.load-icon { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); font-size: 1.2rem; }
@keyframes spin { to { transform: translate(-50%, -50%) rotate(360deg); } }
.load-msg { font-size: 1rem; letter-spacing: .12em; margin-bottom: .4rem; }
.load-sub { font-size: .8rem; color: #888; letter-spacing: .06em; }
.error-state { text-align: center; padding: 4rem 1rem; }
.error-icon { font-size: 2.5rem; margin-bottom: 1rem; }

/* ── Summary bar ────────────────────────────────────────── */
.summary-bar {
  display: flex;
  justify-content: center;
  gap: 0;
  padding: 1.2rem 2rem;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
}
.sum-item { text-align: center; padding: .5rem 1.5rem; }
.sum-val { display: block; font-size: 1.8rem; font-weight: 800; letter-spacing: .04em; }
.sum-label { display: block; font-size: .65rem; letter-spacing: .14em; color: #888; margin-top: .2rem; }
.sum-divider { width: 1px; background: rgba(255,255,255,.08); margin: .5rem 0; }
.pulse { animation: pulse-glow 1.2s ease-in-out infinite; }
@keyframes pulse-glow {
  0%, 100% { text-shadow: 0 0 6px currentColor; }
  50%       { text-shadow: 0 0 20px currentColor; }
}

/* ── Top Performers ─────────────────────────────────────── */
.top-performers {
  padding: 1.4rem 1.6rem;
  margin-bottom: 1.5rem;
}
.section-title {
  font-size: .8rem;
  letter-spacing: .18em;
  color: #f5a623;
  margin-bottom: 1rem;
  display: flex;
  align-items: center;
  gap: .5rem;
}
.title-icon { font-size: 1rem; }
.performers-row {
  display: flex;
  gap: 1rem;
  overflow-x: auto;
  padding-bottom: .5rem;
}
.performer-card {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  gap: .8rem;
  background: linear-gradient(135deg, rgba(var(--team-color, #00f5ff), 0.06) 0%, rgba(0,0,0,.3) 100%);
  border: 1px solid rgba(255,255,255,.07);
  border-left: 3px solid var(--team-color, #00f5ff);
  border-radius: 10px;
  padding: .7rem 1rem;
  min-width: 200px;
  position: relative;
  overflow: hidden;
}
.performer-rank { font-size: .7rem; color: #888; font-weight: 700; min-width: 16px; }
.performer-img { width: 42px; height: 42px; border-radius: 50%; object-fit: cover; border: 2px solid var(--team-color, #00f5ff); }
.performer-img-placeholder {
  width: 42px; height: 42px; border-radius: 50%;
  background: rgba(0,245,255,.1); display: flex; align-items: center; justify-content: center;
  font-size: 1.1rem; font-weight: 700; color: #00f5ff;
  border: 2px solid rgba(0,245,255,.3);
}
.performer-name { font-size: .82rem; font-weight: 700; color: #e0e0e0; }
.performer-team { font-size: .68rem; color: #888; letter-spacing: .08em; }
.performer-badge { font-size: .58rem; letter-spacing: .1em; font-weight: 700; margin-top: .2rem; }
.performer-stats { display: flex; gap: .5rem; margin-left: auto; }
.pstat { text-align: center; }
.pstat-val { display: block; font-size: .95rem; font-weight: 800; color: #e0e0e0; }
.pstat-lbl { display: block; font-size: .58rem; color: #888; letter-spacing: .1em; }

/* ── Games list ──────────────────────────────────────────── */
.games-list { display: flex; flex-direction: column; gap: 1rem; }
.game-block { overflow: hidden; }
.game-header { padding: 1.2rem 1.4rem; cursor: pointer; transition: background .2s; }
.game-header:hover { background: rgba(255,255,255,.02); }

.game-status-badge {
  display: inline-flex;
  align-items: center;
  gap: .4rem;
  font-size: .65rem;
  letter-spacing: .14em;
  font-weight: 700;
  padding: .25rem .7rem;
  border-radius: 20px;
  margin-bottom: .9rem;
}
.status-dot {
  width: 6px; height: 6px; border-radius: 50%;
}
.status-final    { background: rgba(74,222,128,.12); color: #4ade80; border: 1px solid rgba(74,222,128,.3); }
.status-final .status-dot { background: #4ade80; }
.status-live     { background: rgba(239,68,68,.12); color: #ef4444; border: 1px solid rgba(239,68,68,.3); }
.status-live .status-dot { background: #ef4444; animation: pulse-glow 1s infinite; }
.status-scheduled { background: rgba(255,255,255,.06); color: #888; border: 1px solid rgba(255,255,255,.1); }
.status-scheduled .status-dot { background: #888; }

.matchup-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: .8rem;
}
.team-side {
  display: flex;
  align-items: center;
  gap: .8rem;
  flex: 1;
}
.away-side { justify-content: flex-start; }
.home-side { justify-content: flex-end; }
.team-logo { width: 48px; height: 48px; object-fit: contain; }
.team-info { display: flex; flex-direction: column; }
.team-info-right { text-align: right; }
.team-abbr { font-size: 1.1rem; font-weight: 800; color: #e0e0e0; letter-spacing: .04em; }
.team-record { font-size: .7rem; color: #888; }
.team-score {
  font-size: 2.2rem;
  font-weight: 900;
  color: #888;
  letter-spacing: .02em;
  font-variant-numeric: tabular-nums;
  transition: color .3s;
}
.score-winner { color: #e0e0e0; }
.winner .team-abbr { color: #00f5ff; }

/* Quarter scores */
.quarters-block { flex: 0 0 auto; text-align: center; }
.q-row { display: flex; gap: .5rem; justify-content: center; margin-bottom: .2rem; }
.q-cell { font-size: .72rem; color: #888; width: 28px; text-align: center; }
.q-header .q-cell { color: #555; font-size: .62rem; letter-spacing: .08em; margin-bottom: .1rem; }
.q-final { font-weight: 700; color: #e0e0e0; }

.vs-separator { font-size: 1rem; color: #555; font-weight: 700; padding: 0 1rem; }

.venue-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.venue-label { font-size: .7rem; color: #666; }
.expand-hint { font-size: .65rem; color: #00f5ff; letter-spacing: .12em; cursor: pointer; }

/* ── Box Score Table ────────────────────────────────────── */
.box-score { border-top: 1px solid rgba(255,255,255,.06); }
.team-box { padding: 1rem 1.4rem; }
.team-box + .team-box { border-top: 1px solid rgba(255,255,255,.06); }
.team-box-header {
  display: flex; align-items: center; gap: .6rem;
  font-size: .75rem; letter-spacing: .14em; color: #00f5ff;
  font-weight: 700; margin-bottom: .8rem;
}
.box-team-logo { width: 24px; height: 24px; object-fit: contain; }

.stats-table-wrapper { overflow-x: auto; }
.stats-table {
  width: 100%;
  border-collapse: collapse;
  font-size: .74rem;
  min-width: 600px;
}
.stats-table th {
  color: #555;
  font-size: .62rem;
  letter-spacing: .1em;
  padding: .35rem .5rem;
  text-align: center;
  border-bottom: 1px solid rgba(255,255,255,.07);
  white-space: nowrap;
}
.stats-table th.col-player { text-align: left; padding-left: .2rem; }
.stats-table td {
  padding: .42rem .5rem;
  text-align: center;
  color: #aaa;
  border-bottom: 1px solid rgba(255,255,255,.04);
  white-space: nowrap;
}
.stats-table td.col-player { text-align: left; }

.starter-row td { color: #c8c8c8; }
.hot-row  { background: rgba(245, 166, 35, 0.05); }
.good-row { background: rgba(0, 245, 255, 0.03); }
.dnp-row td { color: #444; font-style: italic; }
.dnp-reason { text-align: left !important; }

.player-cell { display: flex; align-items: center; gap: .5rem; min-width: 150px; }
.player-thumb { width: 26px; height: 26px; border-radius: 50%; object-fit: cover; }
.player-thumb-placeholder {
  width: 26px; height: 26px; border-radius: 50%;
  background: rgba(0,245,255,.08); display: flex; align-items: center;
  justify-content: center; font-size: .75rem; color: #00f5ff; font-weight: 700;
}
.player-cell-info { display: flex; flex-direction: column; }
.player-short-name { font-size: .75rem; font-weight: 600; color: #d0d0d0; line-height: 1.2; }
.player-pos { font-size: .6rem; color: #666; }

.pts-cell { font-weight: 700; }
.elite-pts { color: #f5a623 !important; text-shadow: 0 0 8px rgba(245,166,35,.5); }
.hot-pts   { color: #00f5ff !important; }
.pct-text  { color: #555; font-size: .65rem; }

.plus-pm  { color: #4ade80; font-weight: 700; }
.minus-pm { color: #ef4444; font-weight: 600; }

/* Badges */
.inline-badge {
  font-size: .55rem; font-weight: 700; letter-spacing: .08em;
  padding: .1rem .35rem; border-radius: 4px; margin-left: .3rem;
}
.badge-elite     { background: rgba(245,166,35,.2); color: #f5a623; border: 1px solid rgba(245,166,35,.4); }
.badge-fire      { background: rgba(239,68,68,.15); color: #ef4444; border: 1px solid rgba(239,68,68,.3); }
.badge-hot       { background: rgba(0,245,255,.12); color: #00f5ff; border: 1px solid rgba(0,245,255,.25); }
.badge-tripledbl { background: rgba(168,85,247,.15); color: #a855f7; border: 1px solid rgba(168,85,247,.35); }
.badge-dbldbl    { background: rgba(74,222,128,.12); color: #4ade80; border: 1px solid rgba(74,222,128,.25); }
.badge-lockdown  { background: rgba(99,102,241,.12); color: #818cf8; border: 1px solid rgba(99,102,241,.25); }

/* ── Transitions ─────────────────────────────────────────── */
.slide-down-enter-active { transition: all .35s ease; max-height: 2000px; }
.slide-down-leave-active { transition: all .25s ease; max-height: 2000px; }
.slide-down-enter-from, .slide-down-leave-to { max-height: 0; opacity: 0; }

.animate-in { animation: fadeSlideIn .45s ease both; animation-delay: var(--delay, 0s); }
@keyframes fadeSlideIn {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* ── Shared ─────────────────────────────────────────────── */
.glass-card {
  background: rgba(255,255,255,.03);
  border: 1px solid rgba(255,255,255,.07);
  border-radius: 14px;
  backdrop-filter: blur(10px);
}
.btn-neon {
  border: 1px solid rgba(0,245,255,.4);
  background: rgba(0,245,255,.05);
  color: #00f5ff;
  padding: .5rem 1.2rem;
  border-radius: 6px;
  font-size: .75rem;
  letter-spacing: .12em;
  cursor: pointer;
  transition: all .2s;
}
.btn-neon:hover { background: rgba(0,245,255,.12); box-shadow: 0 0 12px rgba(0,245,255,.25); }
.neon-text-cyan  { color: #00f5ff; }
.neon-text-green { color: #4ade80; }
.neon-text-gold  { color: #f5a623; }
.neon-text-red   { color: #ef4444; }
</style>
