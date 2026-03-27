<template>
  <div class="standings-view">

    <!-- Header -->
    <header class="st-header">
      <button class="btn-back" @click="$emit('back')">← BACK</button>
      <div class="header-center">
        <span class="dot"></span>
        <span>COURT — LEAGUE STANDINGS</span>
        <span class="dot"></span>
      </div>
      <div class="season-tag">2025–26</div>
    </header>

    <!-- Loading -->
    <div v-if="loading" class="center-state">
      <div class="spinner">
        <div class="sp sp1"/><div class="sp sp2"/><div class="sp sp3"/>
        <span class="sp-icon">🏆</span>
      </div>
      <p class="cyan">Fetching standings…</p>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="center-state">
      <p class="red">⚠ {{ error }}</p>
      <button class="btn-back" @click="load">RETRY</button>
    </div>

    <template v-else-if="data">

      <!-- Tabs -->
      <div class="tabs-row">
        <div class="tabs">
          <button
            v-for="t in tabs" :key="t.id"
            :class="['tab', { active: activeTab === t.id }]"
            @click="activeTab = t.id"
          >{{ t.label }}</button>
        </div>
        <div class="legend">
          <span class="leg-item"><span class="leg-dot playoff"></span>Playoff (1–6)</span>
          <span class="leg-item"><span class="leg-dot playin"></span>Play-In (7–10)</span>
          <span class="leg-item"><span class="leg-dot lottery"></span>Lottery (11–15)</span>
        </div>
      </div>

      <!-- ── Single conference (East / West) ──────────────── -->
      <Transition name="fade" mode="out-in">
        <div v-if="activeTab !== 'league'" :key="activeTab" class="table-wrap glass">
          <table v-if="activeConf" class="st-table">
            <thead>
              <tr>
                <th class="th-rank">#</th>
                <th class="th-team">TEAM</th>
                <th>W</th>
                <th>L</th>
                <th>PCT</th>
                <th>GB</th>
                <th>HOME</th>
                <th>AWAY</th>
                <th>L10</th>
                <th>STRK</th>
                <th>PPG</th>
                <th>OPP</th>
                <th>DIFF</th>
              </tr>
            </thead>
            <tbody>
              <template v-for="(team, i) in activeConf.teams" :key="team.id">
                <!-- Divider rows -->
                <tr v-if="i === 6" class="divider-row playin-divider">
                  <td colspan="13"><span>— Play-In Zone —</span></td>
                </tr>
                <tr v-else-if="i === 10" class="divider-row lottery-divider">
                  <td colspan="13"><span>— Lottery Zone —</span></td>
                </tr>

                <tr :class="['team-row', 'zone-' + team.zone]" :style="`--delay:${i*0.03}s`">
                  <td class="td-rank">
                    <span :class="['seed', 'seed-' + team.zone]">{{ team.seed }}</span>
                  </td>
                  <td class="td-team">
                    <img v-if="team.logo" :src="team.logo" class="t-logo" :alt="team.abbreviation" />
                    <div v-else class="t-logo-ph" :style="`background:${team.primaryColor}22`">
                      {{ team.abbreviation[0] }}
                    </div>
                    <div class="t-names">
                      <span class="t-name">{{ team.shortName }}</span>
                      <span class="t-record-sm">{{ team.wins }}–{{ team.losses }}</span>
                    </div>
                    <span v-if="team.clincher" :class="['clinch', 'cl-' + team.clincher.toLowerCase()]">
                      {{ clinchChar(team.clincher) }}
                    </span>
                  </td>
                  <td class="td-num bold">{{ team.wins }}</td>
                  <td class="td-num dim">{{ team.losses }}</td>
                  <td class="td-pct">
                    <div class="pct-wrap">
                      <span class="pct-val">{{ fmtPct(team.winPct) }}</span>
                      <div class="pct-track">
                        <div class="pct-fill" :style="`width:${team.winPct*100}%;background:${team.primaryColor}`"/>
                      </div>
                    </div>
                  </td>
                  <td class="td-num dim">{{ team.gamesBack }}</td>
                  <td class="td-num">{{ team.homeRecord }}</td>
                  <td class="td-num">{{ team.roadRecord }}</td>
                  <td :class="['td-num', l10Class(team.lastTen)]">{{ team.lastTen }}</td>
                  <td class="td-strk">
                    <span :class="['strk', streakClass(team.streak)]">{{ team.streak?.display || '–' }}</span>
                  </td>
                  <td class="td-num">{{ team.ppg }}</td>
                  <td class="td-num dim">{{ team.oppg }}</td>
                  <td :class="['td-num', team.pointDiff > 0 ? 'pos' : 'neg']">
                    {{ team.pointDiff > 0 ? '+' : '' }}{{ team.pointDiff }}
                  </td>
                </tr>
              </template>
            </tbody>
          </table>
        </div>

        <!-- ── League view: East + West side by side ───── -->
        <div v-else key="league" class="dual-wrap">
          <div v-for="conf in data.conferences" :key="conf.abbreviation" class="table-wrap glass">
            <div class="conf-title-bar">{{ conf.name }} Conference</div>
            <table class="st-table compact">
              <thead>
                <tr>
                  <th class="th-rank">#</th>
                  <th class="th-team">TEAM</th>
                  <th>W</th>
                  <th>L</th>
                  <th>PCT</th>
                  <th>GB</th>
                  <th>L10</th>
                  <th>STRK</th>
                </tr>
              </thead>
              <tbody>
                <template v-for="(team, i) in conf.teams" :key="team.id">
                  <tr v-if="i === 6"  class="divider-row playin-divider"><td colspan="8"><span>Play-In</span></td></tr>
                  <tr v-else-if="i === 10" class="divider-row lottery-divider"><td colspan="8"><span>Lottery</span></td></tr>
                  <tr :class="['team-row', 'zone-' + team.zone]" :style="`--delay:${i*0.03}s`">
                    <td class="td-rank">
                      <span :class="['seed', 'seed-' + team.zone]">{{ team.seed }}</span>
                    </td>
                    <td class="td-team">
                      <img v-if="team.logo" :src="team.logo" class="t-logo" :alt="team.abbreviation" />
                      <div v-else class="t-logo-ph" :style="`background:${team.primaryColor}22`">{{ team.abbreviation[0] }}</div>
                      <div class="t-names">
                        <span class="t-name">{{ team.abbreviation }}</span>
                      </div>
                      <span v-if="team.clincher" :class="['clinch', 'cl-' + team.clincher.toLowerCase()]">{{ clinchChar(team.clincher) }}</span>
                    </td>
                    <td class="td-num bold">{{ team.wins }}</td>
                    <td class="td-num dim">{{ team.losses }}</td>
                    <td class="td-num">{{ fmtPct(team.winPct) }}</td>
                    <td class="td-num dim">{{ team.gamesBack }}</td>
                    <td :class="['td-num', l10Class(team.lastTen)]">{{ team.lastTen }}</td>
                    <td class="td-strk">
                      <span :class="['strk', streakClass(team.streak)]">{{ team.streak?.display || '–' }}</span>
                    </td>
                  </tr>
                </template>
              </tbody>
            </table>
          </div>
        </div>
      </Transition>

      <!-- ── Power Index ───────────────────────────────── -->
      <section class="power-wrap glass">
        <div class="power-header">
          <span class="power-title">⚡ POWER INDEX</span>
          <span class="power-sub">All 30 teams · ranked by win %</span>
        </div>
        <div class="power-grid">
          <div
            v-for="(team, i) in data.league"
            :key="team.id"
            :class="['pi-card', 'zone-' + team.zone]"
            :style="`--tc:${team.primaryColor}; animation-delay:${i*0.02}s`"
          >
            <span class="pi-rank">#{{ team.leagueRank }}</span>
            <img v-if="team.logo" :src="team.logo" class="pi-logo" :alt="team.abbreviation" />
            <div class="pi-info">
              <span class="pi-abbr">{{ team.abbreviation }}</span>
              <span class="pi-conf">{{ team.conference }}</span>
            </div>
            <div class="pi-bar-wrap">
              <div class="pi-bar" :style="`width:${team.winPct*100}%;background:${team.primaryColor}`"/>
            </div>
            <span class="pi-pct">{{ (team.winPct*100).toFixed(0) }}%</span>
          </div>
        </div>
      </section>

    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

defineEmits(['back'])

const loading   = ref(true)
const error     = ref(null)
const data      = ref(null)
const activeTab = ref('east')

const tabs = [
  { id: 'east',   label: 'EASTERN'  },
  { id: 'west',   label: 'WESTERN'  },
  { id: 'league', label: 'LEAGUE'   },
]

const activeConf = computed(() => {
  if (!data.value) return null
  return data.value.conferences.find(c =>
    c.name.toLowerCase().startsWith(activeTab.value === 'east' ? 'east' : 'west')
  ) || null
})

function fmtPct(v) {
  const s = (v * 100).toFixed(1)
  return s + '%'
}

function clinchChar(c) {
  return { CLINCHED: 'x', DIV: 'y', ELIMINATED: 'e' }[c] ?? c[0]
}

function streakClass(s) {
  if (!s) return ''
  return s.type === 'W' ? 'strk-w' : s.type === 'L' ? 'strk-l' : ''
}

function l10Class(l10) {
  if (!l10) return ''
  const w = parseInt((l10 || '').split('-')[0] || 0)
  return w >= 7 ? 'hot' : w <= 3 ? 'cold' : ''
}

async function load() {
  loading.value = true
  error.value   = null
  try {
    const res = await fetch('/standings/full')
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    data.value = await res.json()
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
/* ─── Root ────────────────────────────────────────────────── */
* { box-sizing: border-box; }
.standings-view {
  position: relative; z-index: 10;
  min-height: 100vh; padding: 0 1rem 5rem;
  max-width: 1180px; margin: 0 auto;
  color: #c8c8c8;
}

/* ─── Header ──────────────────────────────────────────────── */
.st-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 1.1rem 0; margin-bottom: 1.2rem;
  border-bottom: 1px solid rgba(0,245,255,.12);
}
.header-center {
  display: flex; align-items: center; gap: .5rem;
  font-size: .78rem; letter-spacing: .2em; color: #00f5ff; font-weight: 700;
}
.dot { width: 5px; height: 5px; border-radius: 50%; background: #00f5ff; box-shadow: 0 0 6px #00f5ff; }
.season-tag {
  font-size: .65rem; color: #f5a623; border: 1px solid rgba(245,166,35,.25);
  padding: .2rem .6rem; border-radius: 20px; letter-spacing: .1em;
}

/* ─── Loading / Error ─────────────────────────────────────── */
.center-state { text-align: center; padding: 5rem 1rem; }
.spinner { position: relative; width: 72px; height: 72px; margin: 0 auto 1.8rem; }
.sp {
  position: absolute; top: 50%; left: 50%;
  transform: translate(-50%,-50%); border-radius: 50%;
  border: 1.5px solid transparent; animation: spin 1.5s linear infinite;
}
.sp1 { width: 64px; height: 64px; border-top-color: #00f5ff; }
.sp2 { width: 46px; height: 46px; border-top-color: #f5a623; animation-direction: reverse; animation-duration: 1.1s; }
.sp3 { width: 28px; height: 28px; border-top-color: #a855f7; animation-duration: .8s; }
.sp-icon { position: absolute; top: 50%; left: 50%; transform: translate(-50%,-50%); font-size: .9rem; }
@keyframes spin { to { transform: translate(-50%,-50%) rotate(360deg); } }
.cyan { color: #00f5ff; font-size: .9rem; letter-spacing: .1em; }
.red  { color: #ef4444; }

/* ─── Tabs + Legend ───────────────────────────────────────── */
.tabs-row {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: .9rem; flex-wrap: wrap; gap: .6rem;
}
.tabs {
  display: flex; gap: 2px; background: rgba(255,255,255,.03);
  border: 1px solid rgba(255,255,255,.07); border-radius: 8px; padding: 3px;
}
.tab {
  padding: .38rem 1.1rem; border: none; background: transparent;
  color: #555; font-size: .68rem; letter-spacing: .14em;
  cursor: pointer; border-radius: 5px; transition: all .2s; font-weight: 700;
}
.tab:hover { color: #999; }
.tab.active { background: rgba(0,245,255,.1); color: #00f5ff; box-shadow: inset 0 0 0 1px rgba(0,245,255,.25); }

.legend { display: flex; gap: .8rem; flex-wrap: wrap; }
.leg-item { display: flex; align-items: center; gap: .35rem; font-size: .62rem; color: #666; letter-spacing: .06em; }
.leg-dot { width: 7px; height: 7px; border-radius: 2px; flex-shrink: 0; }
.leg-dot.playoff { background: rgba(0,245,255,.7); }
.leg-dot.playin  { background: rgba(245,166,35,.7); }
.leg-dot.lottery { background: #2a2a2a; border: 1px solid #333; }

/* ─── Table wrapper ───────────────────────────────────────── */
.table-wrap { overflow-x: auto; margin-bottom: 1rem; }
.glass {
  background: rgba(255,255,255,.025);
  border: 1px solid rgba(255,255,255,.07);
  border-radius: 10px; backdrop-filter: blur(8px);
}

/* ─── Table ───────────────────────────────────────────────── */
.st-table { width: 100%; border-collapse: collapse; min-width: 680px; }
.st-table.compact { min-width: 400px; }

.st-table thead tr {
  border-bottom: 1px solid rgba(255,255,255,.08);
}
.st-table th {
  padding: .55rem .7rem; font-size: .58rem; letter-spacing: .12em;
  color: #3a3a4e; font-weight: 700; text-align: center; white-space: nowrap;
  background: rgba(0,0,0,.15);
}
.th-rank { width: 36px; }
.th-team { text-align: left !important; min-width: 160px; padding-left: .8rem !important; }
.compact .th-team { min-width: 120px; }

/* ─── Divider rows ────────────────────────────────────────── */
.divider-row td {
  padding: 0; height: 22px; text-align: center;
}
.divider-row span {
  font-size: .55rem; letter-spacing: .14em; font-weight: 700;
}
.playin-divider  { background: rgba(245,166,35,.05); border-top: 1px dashed rgba(245,166,35,.25); border-bottom: 1px dashed rgba(245,166,35,.25); }
.playin-divider  span { color: rgba(245,166,35,.6); }
.lottery-divider { background: rgba(255,255,255,.015); border-top: 1px dashed rgba(255,255,255,.1); border-bottom: 1px dashed rgba(255,255,255,.08); }
.lottery-divider span { color: #333; }

/* ─── Team rows ───────────────────────────────────────────── */
.team-row {
  border-bottom: 1px solid rgba(255,255,255,.04);
  animation: rowIn .35s ease both;
  animation-delay: var(--delay, 0s);
  transition: background .15s;
}
.team-row:hover { background: rgba(255,255,255,.04) !important; }
@keyframes rowIn { from { opacity: 0; transform: translateX(-4px); } to { opacity: 1; transform: none; } }

/* Zone tints */
.zone-playoff { background: rgba(0,245,255,.025); }
.zone-playin  { background: rgba(245,166,35,.015); }
.zone-lottery { background: transparent; }

/* ─── Cells ───────────────────────────────────────────────── */
.td-rank { width: 36px; text-align: center; padding: .55rem .4rem; }
.seed {
  display: inline-flex; align-items: center; justify-content: center;
  width: 20px; height: 20px; border-radius: 4px;
  font-size: .65rem; font-weight: 800;
}
.seed-playoff { background: rgba(0,245,255,.12); color: #00f5ff; }
.seed-playin  { background: rgba(245,166,35,.12); color: #f5a623; }
.seed-lottery { background: rgba(255,255,255,.04); color: #444; }

/* Team name cell */
.td-team {
  padding: .45rem .7rem .45rem .8rem;
  display: flex; align-items: center; gap: .55rem;
}
.t-logo {
  width: 26px; height: 26px; object-fit: contain; flex-shrink: 0;
  filter: drop-shadow(0 1px 3px rgba(0,0,0,.6));
}
.compact .t-logo { width: 20px; height: 20px; }
.t-logo-ph {
  width: 26px; height: 26px; border-radius: 4px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  font-size: .6rem; font-weight: 900; color: #888;
}
.t-names { display: flex; flex-direction: column; gap: 1px; }
.t-name  { font-size: .76rem; font-weight: 700; color: #d4d4d4; line-height: 1; white-space: nowrap; }
.t-record-sm { font-size: .55rem; color: #3a3a4a; }
.zone-playoff .t-name { color: #e0e0e0; }
.zone-playin  .t-name { color: #b0b0b0; }
.zone-lottery .t-name { color: #666; }

.clinch {
  font-size: .5rem; font-weight: 900; width: 14px; height: 14px;
  border-radius: 3px; display: inline-flex; align-items: center;
  justify-content: center; flex-shrink: 0; margin-left: .1rem;
}
.cl-clinched   { background: rgba(0,245,255,.15); color: #00f5ff; }
.cl-div        { background: rgba(74,222,128,.13); color: #4ade80; }
.cl-eliminated { background: rgba(239,68,68,.12);  color: #ef4444; }

/* Numeric cells */
.td-num {
  text-align: center; font-size: .72rem; padding: .55rem .5rem;
  font-variant-numeric: tabular-nums; white-space: nowrap;
}
.bold { font-weight: 700; color: #e0e0e0; }
.dim  { color: #3e3e52; }
.pos  { color: #4ade80; font-weight: 600; }
.neg  { color: #ef4444; }
.hot  { color: #4ade80 !important; font-weight: 700; }
.cold { color: #ef4444 !important; }

/* PCT bar */
.td-pct { padding: .4rem .5rem; min-width: 78px; }
.pct-wrap { display: flex; flex-direction: column; align-items: center; gap: 3px; }
.pct-val  { font-size: .68rem; font-variant-numeric: tabular-nums; color: #aaa; }
.pct-track { width: 56px; height: 2px; background: rgba(255,255,255,.07); border-radius: 1px; overflow: hidden; }
.pct-fill  { height: 100%; border-radius: 1px; opacity: .65; transition: width .5s ease; }

/* Streak */
.td-strk { text-align: center; padding: .4rem .5rem; }
.strk {
  display: inline-block; font-size: .62rem; font-weight: 700;
  padding: .15rem .45rem; border-radius: 4px; letter-spacing: .04em;
}
.strk-w { background: rgba(74,222,128,.12); color: #4ade80; }
.strk-l { background: rgba(239,68,68,.1);   color: #ef4444; }

/* ─── League view (dual) ──────────────────────────────────── */
.dual-wrap {
  display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;
}
.conf-title-bar {
  padding: .65rem 1rem; font-size: .7rem; letter-spacing: .16em;
  color: #00f5ff; font-weight: 700;
  border-bottom: 1px solid rgba(255,255,255,.06);
}

/* ─── Power Index ─────────────────────────────────────────── */
.power-wrap { padding: 1rem 1.2rem; }
.power-header {
  display: flex; align-items: baseline; gap: .7rem;
  margin-bottom: .9rem; padding-bottom: .6rem;
  border-bottom: 1px solid rgba(255,255,255,.05);
}
.power-title { font-size: .7rem; letter-spacing: .16em; color: #f5a623; font-weight: 700; }
.power-sub   { font-size: .58rem; color: #3a3a4a; letter-spacing: .06em; }

.power-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
  gap: .45rem;
}
.pi-card {
  display: flex; align-items: center; gap: .4rem;
  padding: .45rem .65rem; border-radius: 6px;
  border: 1px solid rgba(255,255,255,.05);
  background: rgba(255,255,255,.015);
  border-left: 2px solid var(--tc, #444);
  transition: background .15s;
  animation: rowIn .3s ease both;
  animation-delay: var(--delay, 0s);
}
.pi-card:hover { background: rgba(255,255,255,.04); }
.zone-lottery.pi-card { opacity: .65; }

.pi-rank { font-size: .55rem; color: #3a3a4a; font-weight: 700; min-width: 16px; }
.pi-logo { width: 18px; height: 18px; object-fit: contain; flex-shrink: 0; opacity: .85; }
.pi-info { display: flex; flex-direction: column; min-width: 0; }
.pi-abbr { font-size: .64rem; font-weight: 800; color: #c0c0c0; line-height: 1; }
.pi-conf { font-size: .5rem; color: #333; letter-spacing: .06em; }
.pi-bar-wrap { flex: 1; height: 3px; background: rgba(255,255,255,.06); border-radius: 2px; overflow: hidden; }
.pi-bar  { height: 100%; border-radius: 2px; opacity: .7; transition: width .6s ease; }
.pi-pct  { font-size: .6rem; color: #777; font-variant-numeric: tabular-nums; min-width: 30px; text-align: right; }

/* ─── Transitions ─────────────────────────────────────────── */
.fade-enter-active, .fade-leave-active { transition: opacity .2s ease, transform .2s ease; }
.fade-enter-from { opacity: 0; transform: translateY(6px); }
.fade-leave-to   { opacity: 0; transform: translateY(-4px); }

/* ─── Shared button ───────────────────────────────────────── */
.btn-back {
  border: 1px solid rgba(0,245,255,.3); background: rgba(0,245,255,.04);
  color: #00f5ff; padding: .42rem .9rem; border-radius: 5px;
  font-size: .68rem; letter-spacing: .1em; cursor: pointer; transition: all .2s;
}
.btn-back:hover { background: rgba(0,245,255,.1); }

/* ─── Responsive ──────────────────────────────────────────── */
@media (max-width: 720px) {
  .dual-wrap { grid-template-columns: 1fr; }
  .power-grid { grid-template-columns: repeat(auto-fill, minmax(145px, 1fr)); }
  .header-center { font-size: .65rem; }
}
</style>
