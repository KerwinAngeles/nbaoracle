<template>
  <div class="search-view">
    <!-- Header hero ─────────────────────────────────────── -->
    <header class="hero">
      <!-- Orbital rings -->
      <div class="orbital-container">
        <div class="ring ring-1"></div>
        <div class="ring ring-2"></div>
        <div class="ring ring-3"></div>
        <div class="orb-core">
          <span class="orb-icon">🏀</span>
          <div class="orb-pulse"></div>
        </div>
      </div>

      <!-- Title -->
      <div class="hero-text">
        <div class="hero-tag">// SYSTEM ONLINE — 2025-26 SEASON</div>
        <h1 class="hero-title">
          <span class="title-line-1">NEURAL</span>
          <span class="title-line-2 neon-text-cyan">HOOP</span>
        </h1>
        <p class="hero-sub">
          Championship Intelligence · Powered by AI + ESPN Live Data
        </p>
      </div>
    </header>

    <!-- Search section ──────────────────────────────────── -->
    <section class="search-section">
      <div class="search-box glass-card">
        <div class="search-label">
          <span class="label-dot"></span>
          ENTER TEAM DESIGNATION
        </div>
        <div class="input-wrapper">
          <span class="input-icon">⬡</span>
          <input
            v-model="query"
            type="text"
            class="search-input"
            placeholder="Los Angeles Lakers, Boston Celtics…"
            list="team-list"
            autocomplete="off"
            @keydown.enter="submit"
            @input="onInput"
          />
          <datalist id="team-list">
            <option v-for="t in teams" :key="t.name" :value="t.name" />
          </datalist>
          <button class="btn-neon search-btn" @click="submit" :disabled="!query.trim()">
            <span>ANALYZE</span>
            <span class="btn-arrow">→</span>
          </button>
        </div>
        <div v-if="error" class="search-error">⚠ {{ error }}</div>
      </div>
    </section>

    <!-- CTAs row ───────────────────────────────────────── -->
    <section class="games-cta">
      <button class="btn-games" @click="emit('games')">
        <span class="games-icon">🏀</span>
        <div class="games-text">
          <span class="games-title">TODAY'S GAME PREDICTOR</span>
          <span class="games-sub">AI predictions for all NBA games today</span>
        </div>
        <span class="games-arrow">→</span>
      </button>
      <button class="btn-games btn-pulse" @click="emit('boxscore')">
        <span class="games-icon">📊</span>
        <div class="games-text">
          <span class="games-title">PULSE — LIVE BOX SCORES</span>
          <span class="games-sub">Results & player stats for today's games</span>
        </div>
        <span class="games-arrow">→</span>
      </button>
      <button class="btn-games btn-standings" @click="emit('standings')">
        <span class="games-icon">🏆</span>
        <div class="games-text">
          <span class="games-title">COURT — LEAGUE STANDINGS</span>
          <span class="games-sub">East · West · Power Index for all 30 teams</span>
        </div>
        <span class="games-arrow">→</span>
      </button>
    </section>

    <!-- Team grid ───────────────────────────────────────── -->
    <section class="team-grid-section" v-if="teams.length">
      <div class="hex-divider">
        <span>// SELECT TARGET TEAM</span>
      </div>

      <div class="team-grid">
        <button
          v-for="team in teams"
          :key="team.name"
          class="team-card glass-card"
          @click="selectTeam(team)"
        >
          <div class="team-card-inner">
            <img
              v-if="team.logo"
              :src="team.logo"
              :alt="team.name"
              class="team-logo"
              loading="lazy"
            />
            <div v-else class="team-logo-placeholder">🏀</div>
            <div class="team-name">{{ team.abbreviation }}</div>
          </div>
          <div class="team-card-glow"></div>
        </button>
      </div>
    </section>

    <!-- Loading teams indicator -->
    <div v-if="loadingTeams" class="loading-teams">
      <div class="loading-dot"></div>
      <span>Loading team database…</span>
    </div>

    <!-- Footer ──────────────────────────────────────────── -->
    <footer class="hero-footer">
      <div class="hex-divider"><span>// NEURALHOOP v2.0</span></div>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const emit = defineEmits(['analyze', 'games', 'boxscore', 'standings'])

const query       = ref('')
const teams       = ref([])
const error       = ref('')
const loadingTeams = ref(true)

onMounted(async () => {
  try {
    const res = await fetch('/teams')
    teams.value = await res.json()
  } catch {
    // silently fail — team grid is optional
  } finally {
    loadingTeams.value = false
  }
})

function onInput() {
  error.value = ''
}

function selectTeam(team) {
  query.value = team.name
  submit()
}

function submit() {
  const q = query.value.trim()
  if (!q) return
  error.value = ''
  emit('analyze', q)
}
</script>

<style scoped>
.search-view {
  position: relative;
  z-index: 2;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 0 20px 60px;
}

/* ── Hero ───────────────────────────────────────────────── */
.hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 32px;
  padding: 60px 0 40px;
}

/* Orbital rings */
.orbital-container {
  position: relative;
  width: 160px;
  height: 160px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.ring {
  position: absolute;
  border-radius: 50%;
  border: 1px solid transparent;
}

.ring-1 {
  width: 100%;
  height: 100%;
  border-color: rgba(0,245,255,0.5);
  animation: spin-slow 8s linear infinite;
  border-top-color: var(--neon-cyan);
  box-shadow: 0 0 15px rgba(0,245,255,0.3);
}

.ring-2 {
  width: 75%;
  height: 75%;
  border-color: rgba(123,47,255,0.4);
  animation: spin-reverse 5s linear infinite;
  border-right-color: var(--neon-purple);
  box-shadow: 0 0 15px rgba(123,47,255,0.3);
}

.ring-3 {
  width: 50%;
  height: 50%;
  border-color: rgba(255,215,0,0.3);
  animation: spin-slow 3s linear infinite;
  border-bottom-color: var(--neon-gold);
  box-shadow: 0 0 10px rgba(255,215,0,0.3);
}

.orb-core {
  position: relative;
  width: 56px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: radial-gradient(circle, rgba(0,245,255,0.15), transparent);
  border-radius: 50%;
  animation: float 4s ease-in-out infinite;
}

.orb-icon { font-size: 2rem; filter: drop-shadow(0 0 10px rgba(0,245,255,0.8)); }

.orb-pulse {
  position: absolute;
  inset: -12px;
  border-radius: 50%;
  border: 2px solid rgba(0,245,255,0.2);
  animation: pulse-glow 2s ease-in-out infinite;
}

/* Title */
.hero-text {
  text-align: center;
}

.hero-tag {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--neon-cyan);
  letter-spacing: 0.2em;
  opacity: 0.7;
  margin-bottom: 12px;
}

.hero-title {
  display: flex;
  flex-direction: column;
  line-height: 1;
  font-family: var(--font-display);
  font-weight: 900;
}

.title-line-1 {
  font-size: clamp(3rem, 8vw, 5.5rem);
  color: var(--text-primary);
  letter-spacing: 0.3em;
}

.title-line-2 {
  font-size: clamp(4rem, 12vw, 8rem);
  letter-spacing: 0.15em;
  background: linear-gradient(135deg, var(--neon-cyan) 0%, var(--neon-purple) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: none;
  filter: drop-shadow(0 0 30px rgba(0,245,255,0.5));
}

.hero-sub {
  font-family: var(--font-body);
  font-size: 1rem;
  color: var(--text-secondary);
  letter-spacing: 0.08em;
  margin-top: 16px;
  font-weight: 500;
}

/* ── Search box ─────────────────────────────────────────── */
.search-section {
  width: 100%;
  max-width: 700px;
  animation: slide-up 0.6s ease both;
  animation-delay: 0.2s;
}

.search-box {
  padding: 28px 32px;
  animation: border-glow-pulse 3s ease-in-out infinite;
}

.search-label {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--neon-cyan);
  letter-spacing: 0.2em;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.label-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--neon-green);
  box-shadow: var(--glow-green);
  animation: pulse-glow 1.5s ease-in-out infinite;
}

.input-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
  background: rgba(0,245,255,0.03);
  border: 1px solid var(--border-cyan);
  border-radius: 6px;
  padding: 4px 4px 4px 16px;
  transition: border-color 0.3s, box-shadow 0.3s;
}

.input-wrapper:focus-within {
  border-color: var(--neon-cyan);
  box-shadow: 0 0 20px rgba(0,245,255,0.2);
}

.input-icon {
  color: var(--neon-cyan);
  font-size: 1rem;
  opacity: 0.6;
  flex-shrink: 0;
}

.search-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: var(--text-primary);
  font-family: var(--font-body);
  font-size: 1.1rem;
  font-weight: 500;
  padding: 10px 0;
  caret-color: var(--neon-cyan);
}

.search-input::placeholder { color: var(--text-dim); font-weight: 400; }

.search-btn {
  border-radius: 4px;
  padding: 10px 24px;
  font-size: 0.8rem;
  white-space: nowrap;
  flex-shrink: 0;
}

.search-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-arrow {
  transition: transform 0.3s;
  display: inline-block;
}

.search-btn:hover .btn-arrow { transform: translateX(4px); }

.search-error {
  color: var(--neon-red);
  font-family: var(--font-mono);
  font-size: 0.8rem;
  margin-top: 12px;
}

/* ── Games CTA ──────────────────────────────────────────── */
.games-cta {
  width: 100%;
  max-width: 700px;
  margin-top: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  animation: slide-up 0.6s ease both;
  animation-delay: 0.35s;
}

.btn-games {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 18px 24px;
  background: linear-gradient(135deg, rgba(123,47,255,0.12), rgba(0,245,255,0.06));
  border: 1px solid rgba(123,47,255,0.4);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  text-align: left;
  color: inherit;
  position: relative;
  overflow: hidden;
}

.btn-games::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(123,47,255,0.2), rgba(0,245,255,0.1));
  opacity: 0;
  transition: opacity 0.3s;
}

.btn-games:hover::before { opacity: 1; }
.btn-games:hover {
  border-color: var(--neon-purple);
  box-shadow: 0 0 30px rgba(123,47,255,0.25);
  transform: translateY(-2px);
}

.games-icon { font-size: 2rem; flex-shrink: 0; filter: drop-shadow(0 0 8px rgba(123,47,255,0.6)); }

.games-text {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.games-title {
  font-family: var(--font-display);
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--neon-purple);
  letter-spacing: 0.15em;
}

.games-sub {
  font-family: var(--font-body);
  font-size: 0.82rem;
  color: var(--text-secondary);
}

.games-arrow {
  font-size: 1.2rem;
  color: var(--neon-purple);
  transition: transform 0.3s;
}
.btn-games:hover .games-arrow { transform: translateX(4px); }

.btn-pulse {
  background: linear-gradient(135deg, rgba(0,245,255,0.08), rgba(74,222,128,0.05));
  border-color: rgba(0,245,255,0.35);
}
.btn-pulse:hover { border-color: rgba(0,245,255,0.7); box-shadow: 0 0 20px rgba(0,245,255,0.15); }
.btn-pulse .games-arrow { color: #00f5ff; }

.btn-standings {
  background: linear-gradient(135deg, rgba(245,166,35,0.08), rgba(168,85,247,0.05));
  border-color: rgba(245,166,35,0.35);
}
.btn-standings:hover { border-color: rgba(245,166,35,0.7); box-shadow: 0 0 20px rgba(245,166,35,0.15); }
.btn-standings .games-arrow { color: #f5a623; }

/* ── Team grid ──────────────────────────────────────────── */
.team-grid-section {
  width: 100%;
  max-width: 1000px;
  margin-top: 40px;
  animation: slide-up 0.6s ease both;
  animation-delay: 0.4s;
}

.team-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(90px, 1fr));
  gap: 10px;
}

.team-card {
  position: relative;
  padding: 12px 8px;
  cursor: pointer;
  background: none;
  border: none;
  text-align: center;
  transition: all 0.25s ease;
  border: 1px solid var(--border-cyan);
  border-radius: 10px;
  background: var(--bg-card);
  overflow: hidden;
}

.team-card:hover {
  transform: translateY(-4px) scale(1.05);
  border-color: var(--neon-cyan);
  box-shadow: 0 8px 30px rgba(0,245,255,0.2);
  background: var(--bg-card-hover);
}

.team-card-inner {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.team-logo {
  width: 44px;
  height: 44px;
  object-fit: contain;
  filter: drop-shadow(0 0 8px rgba(0,245,255,0.3));
  transition: filter 0.3s;
}

.team-card:hover .team-logo {
  filter: drop-shadow(0 0 14px rgba(0,245,255,0.7));
}

.team-logo-placeholder { font-size: 2rem; }

.team-name {
  font-family: var(--font-mono);
  font-size: 0.65rem;
  color: var(--neon-cyan);
  letter-spacing: 0.1em;
}

.team-card-glow {
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at center, rgba(0,245,255,0.06) 0%, transparent 70%);
  opacity: 0;
  transition: opacity 0.3s;
}

.team-card:hover .team-card-glow { opacity: 1; }

/* ── Loading teams ──────────────────────────────────────── */
.loading-teams {
  display: flex;
  align-items: center;
  gap: 12px;
  color: var(--text-dim);
  font-family: var(--font-mono);
  font-size: 0.8rem;
  margin-top: 40px;
}

.loading-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--neon-cyan);
  animation: pulse-glow 1s ease-in-out infinite;
}

/* ── Footer ─────────────────────────────────────────────── */
.hero-footer {
  margin-top: 60px;
  width: 100%;
  max-width: 600px;
  opacity: 0.5;
}
</style>
