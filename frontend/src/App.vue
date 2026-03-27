<template>
  <div class="app-root">
    <!-- Particle canvas background -->
    <canvas ref="canvas" class="particle-canvas"></canvas>

    <!-- Scanline overlay effect -->
    <div class="scanline-overlay"></div>

    <!-- Grid background -->
    <div class="grid-bg circuit-bg"></div>

    <!-- Screen router -->
    <Transition name="screen" mode="out-in">
      <SearchView
        v-if="screen === 'search'"
        key="search"
        @analyze="startAnalysis"
        @games="screen = 'games'"
        @boxscore="screen = 'boxscore'"
        @standings="screen = 'standings'"
      />
      <LoadingView
        v-else-if="screen === 'loading'"
        key="loading"
        :team-name="pendingTeam"
      />
      <ResultsView
        v-else-if="screen === 'results'"
        key="results"
        :payload="result"
        @back="reset"
      />
      <GamesView
        v-else-if="screen === 'games'"
        key="games"
        @back="reset"
      />
      <BoxScoreView
        v-else-if="screen === 'boxscore'"
        key="boxscore"
        @back="reset"
      />
      <StandingsView
        v-else-if="screen === 'standings'"
        key="standings"
        @back="reset"
      />
    </Transition>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import SearchView from './views/SearchView.vue'
import LoadingView from './views/LoadingView.vue'
import ResultsView from './views/ResultsView.vue'
import GamesView from './views/GamesView.vue'
import BoxScoreView from './views/BoxScoreView.vue'
import StandingsView from './views/StandingsView.vue'

/* ── State ─────────────────────────────────────────────── */
const screen      = ref('search')
const pendingTeam = ref('')
const result      = ref(null)
const canvas      = ref(null)

/* ── Analysis flow ─────────────────────────────────────── */
async function startAnalysis(teamName) {
  pendingTeam.value = teamName
  screen.value = 'loading'

  try {
    const res = await fetch('/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ team: teamName }),
    })
    if (!res.ok) {
      const err = await res.json()
      throw new Error(err.detail || 'Analysis failed')
    }
    result.value = await res.json()
    screen.value = 'results'
  } catch (e) {
    alert(`Error: ${e.message}`)
    screen.value = 'search'
  }
}

function reset() {
  screen.value = 'search'
  result.value = null
}

/* ── Particle system ───────────────────────────────────── */
let animFrame = null
const particles = []

function initParticles() {
  const cvs = canvas.value
  if (!cvs) return
  const ctx = cvs.getContext('2d')

  function resize() {
    cvs.width  = window.innerWidth
    cvs.height = window.innerHeight
  }
  resize()
  window.addEventListener('resize', resize)

  // Create stars
  for (let i = 0; i < 180; i++) {
    particles.push({
      x: Math.random() * cvs.width,
      y: Math.random() * cvs.height,
      r: Math.random() * 1.5 + 0.2,
      speed: Math.random() * 0.3 + 0.05,
      alpha: Math.random() * 0.7 + 0.2,
      pulse: Math.random() * Math.PI * 2,
    })
  }

  // Occasional data-lines (horizontal dashes)
  const lines = []
  for (let i = 0; i < 6; i++) {
    lines.push({
      x: Math.random() * cvs.width,
      y: Math.random() * cvs.height,
      len: Math.random() * 120 + 40,
      speed: (Math.random() * 1.5 + 0.5) * (Math.random() < 0.5 ? 1 : -1),
      alpha: Math.random() * 0.3 + 0.1,
    })
  }

  function draw() {
    ctx.clearRect(0, 0, cvs.width, cvs.height)

    // Draw data lines
    lines.forEach(l => {
      l.x += l.speed
      if (l.x > cvs.width + 200) l.x = -200
      if (l.x < -200) l.x = cvs.width + 200

      const grad = ctx.createLinearGradient(l.x, l.y, l.x + l.len, l.y)
      grad.addColorStop(0, 'transparent')
      grad.addColorStop(0.5, `rgba(0,245,255,${l.alpha})`)
      grad.addColorStop(1, 'transparent')
      ctx.strokeStyle = grad
      ctx.lineWidth = 1
      ctx.beginPath()
      ctx.moveTo(l.x, l.y)
      ctx.lineTo(l.x + l.len, l.y)
      ctx.stroke()
    })

    // Draw stars
    particles.forEach(p => {
      p.y -= p.speed
      p.pulse += 0.02
      const a = p.alpha * (0.6 + 0.4 * Math.sin(p.pulse))
      if (p.y < 0) {
        p.y = cvs.height
        p.x = Math.random() * cvs.width
      }
      ctx.beginPath()
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
      ctx.fillStyle = `rgba(0,245,255,${a})`
      ctx.fill()
    })

    animFrame = requestAnimationFrame(draw)
  }
  draw()
}

onMounted(initParticles)
onUnmounted(() => {
  if (animFrame) cancelAnimationFrame(animFrame)
})
</script>

<style scoped>
.app-root {
  position: relative;
  min-height: 100vh;
  width: 100%;
  overflow: hidden;
}

.particle-canvas {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
}

.scanline-overlay {
  position: fixed;
  inset: 0;
  z-index: 1;
  pointer-events: none;
  background: repeating-linear-gradient(
    0deg,
    transparent,
    transparent 2px,
    rgba(0, 0, 0, 0.08) 2px,
    rgba(0, 0, 0, 0.08) 4px
  );
}

.grid-bg {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
}
</style>
