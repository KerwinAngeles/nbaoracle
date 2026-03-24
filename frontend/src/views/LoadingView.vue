<template>
  <div class="loading-view">
    <div class="loading-content">

      <!-- Central animation -->
      <div class="reactor-container">
        <!-- Outer rings -->
        <div class="reactor-ring r1"></div>
        <div class="reactor-ring r2"></div>
        <div class="reactor-ring r3"></div>
        <div class="reactor-ring r4"></div>

        <!-- Core -->
        <div class="reactor-core">
          <div class="core-inner">
            <span class="core-icon">🏀</span>
          </div>
          <div class="core-glow"></div>
        </div>

        <!-- Orbiting dots -->
        <div class="orbit orbit-a"><div class="orbit-dot dot-cyan"></div></div>
        <div class="orbit orbit-b"><div class="orbit-dot dot-purple"></div></div>
        <div class="orbit orbit-c"><div class="orbit-dot dot-gold"></div></div>
      </div>

      <!-- Team name -->
      <div class="loading-team" v-if="teamName">
        <span class="mono-label">ANALYZING</span>
        <h2 class="team-title neon-text-cyan">{{ teamName }}</h2>
      </div>

      <!-- Progress bar -->
      <div class="progress-container">
        <div class="progress-header">
          <span class="progress-label font-mono">{{ step.msg }}</span>
          <span class="progress-pct neon-text-cyan">{{ step.pct }}%</span>
        </div>
        <div class="progress-track">
          <div class="progress-bar" :style="{ width: step.pct + '%' }"></div>
          <div class="progress-glow" :style="{ left: step.pct + '%' }"></div>
        </div>
        <p class="progress-sub">{{ step.sub }}</p>
      </div>

      <!-- Step indicators -->
      <div class="step-list">
        <div
          v-for="(s, i) in steps"
          :key="i"
          class="step-item"
          :class="{
            done: currentStep > i,
            active: currentStep === i,
          }"
        >
          <div class="step-dot">
            <span v-if="currentStep > i" class="step-check">✓</span>
            <span v-else-if="currentStep === i" class="step-spinner"></span>
            <span v-else class="step-num">{{ i + 1 }}</span>
          </div>
          <span class="step-label">{{ s.msg }}</span>
        </div>
      </div>

      <!-- Data stream -->
      <div class="data-stream">
        <span v-for="(line, i) in streamLines" :key="i" class="stream-line" :style="{ animationDelay: i * 0.15 + 's' }">
          {{ line }}
        </span>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  teamName: { type: String, default: '' },
})

const steps = [
  { msg: 'Connecting to ESPN API',    sub: 'Fetching live team data…',         pct: 12 },
  { msg: 'Reading standings',          sub: 'Parsing conference rankings…',     pct: 30 },
  { msg: 'Analyzing statistics',       sub: 'Computing shooting & efficiency…', pct: 52 },
  { msg: 'Scanning roster intel',      sub: 'Identifying key players & injuries…', pct: 72 },
  { msg: 'Consulting the Oracle',      sub: 'AI generating championship analysis…', pct: 91 },
]

const currentStep = ref(0)
const step = ref({ ...steps[0] })
let timer = null

const streamLines = ref([
  '> LOADING ESPN LIVE FEED...',
  '> CROSS-REFERENCING STANDINGS DATA',
  '> CALCULATING EFFICIENCY METRICS',
  '> PARSING ADVANCED STATISTICS',
  '> AI NEURAL ANALYSIS ACTIVE',
  '> CHAMPIONSHIP PROBABILITY ENGINE: ON',
])

onMounted(() => {
  let i = 0
  timer = setInterval(() => {
    i++
    if (i < steps.length) {
      currentStep.value = i
      step.value = steps[i]
    }
  }, 2800)
})

onUnmounted(() => clearInterval(timer))
</script>

<style scoped>
.loading-view {
  position: relative;
  z-index: 2;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 36px;
  max-width: 600px;
  width: 100%;
}

/* ── Reactor ────────────────────────────────────────────── */
.reactor-container {
  position: relative;
  width: 200px;
  height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.reactor-ring {
  position: absolute;
  border-radius: 50%;
  border: 1px solid transparent;
}

.r1 {
  width: 200px; height: 200px;
  border-color: rgba(0,245,255,0.25);
  border-top-color: var(--neon-cyan);
  animation: spin-slow 3s linear infinite;
  box-shadow: 0 0 20px rgba(0,245,255,0.2);
}
.r2 {
  width: 160px; height: 160px;
  border-color: rgba(123,47,255,0.2);
  border-right-color: var(--neon-purple);
  animation: spin-reverse 2s linear infinite;
  box-shadow: 0 0 15px rgba(123,47,255,0.2);
}
.r3 {
  width: 120px; height: 120px;
  border-color: rgba(255,215,0,0.15);
  border-bottom-color: var(--neon-gold);
  animation: spin-slow 1.5s linear infinite;
  box-shadow: 0 0 12px rgba(255,215,0,0.2);
}
.r4 {
  width: 80px; height: 80px;
  border-color: rgba(0,255,136,0.2);
  border-left-color: var(--neon-green);
  animation: spin-reverse 1s linear infinite;
  box-shadow: 0 0 10px rgba(0,255,136,0.2);
}

.reactor-core {
  position: relative;
  z-index: 2;
  width: 52px;
  height: 52px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.core-inner {
  background: radial-gradient(circle, rgba(0,245,255,0.2), transparent);
  border-radius: 50%;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: float 2s ease-in-out infinite;
}

.core-icon { font-size: 2rem; filter: drop-shadow(0 0 10px rgba(0,245,255,0.8)); }

.core-glow {
  position: absolute;
  inset: -16px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(0,245,255,0.3), transparent 70%);
  animation: pulse-glow 1.5s ease-in-out infinite;
}

/* Orbiting dots */
.orbit {
  position: absolute;
  border-radius: 50%;
  animation: spin-slow linear infinite;
}
.orbit-a { width: 200px; height: 200px; animation-duration: 3s; }
.orbit-b { width: 160px; height: 160px; animation-duration: 2s; animation-direction: reverse; }
.orbit-c { width: 120px; height: 120px; animation-duration: 1.5s; }

.orbit-dot {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 8px;
  height: 8px;
  border-radius: 50%;
}
.dot-cyan   { background: var(--neon-cyan);   box-shadow: var(--glow-cyan); }
.dot-purple { background: var(--neon-purple); box-shadow: var(--glow-purple); }
.dot-gold   { background: var(--neon-gold);   box-shadow: var(--glow-gold); }

/* ── Team ───────────────────────────────────────────────── */
.loading-team { text-align: center; }
.mono-label {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--text-dim);
  letter-spacing: 0.3em;
  display: block;
  margin-bottom: 6px;
}
.team-title {
  font-family: var(--font-display);
  font-size: clamp(1.4rem, 4vw, 2rem);
  font-weight: 900;
  letter-spacing: 0.05em;
}

/* ── Progress ───────────────────────────────────────────── */
.progress-container { width: 100%; }
.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.progress-label {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--text-secondary);
}
.progress-pct {
  font-family: var(--font-display);
  font-size: 1rem;
  font-weight: 700;
}

.progress-track {
  position: relative;
  height: 4px;
  background: rgba(0,245,255,0.1);
  border-radius: 2px;
  overflow: visible;
}
.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, var(--neon-purple), var(--neon-cyan));
  border-radius: 2px;
  transition: width 2s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 0 10px rgba(0,245,255,0.5);
}
.progress-glow {
  position: absolute;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--neon-cyan);
  box-shadow: var(--glow-cyan);
  transition: left 2s cubic-bezier(0.4, 0, 0.2, 1);
}
.progress-sub {
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--text-dim);
  margin-top: 10px;
  letter-spacing: 0.05em;
}

/* ── Steps ──────────────────────────────────────────────── */
.step-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  width: 100%;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 14px;
  opacity: 0.3;
  transition: opacity 0.4s;
}
.step-item.done   { opacity: 0.6; }
.step-item.active { opacity: 1; }

.step-dot {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  border: 1px solid var(--border-cyan);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.7rem;
  flex-shrink: 0;
  transition: all 0.3s;
  font-family: var(--font-mono);
}

.step-item.done .step-dot {
  background: rgba(0,255,136,0.1);
  border-color: var(--neon-green);
  color: var(--neon-green);
}
.step-item.active .step-dot {
  background: rgba(0,245,255,0.1);
  border-color: var(--neon-cyan);
  color: var(--neon-cyan);
  box-shadow: 0 0 12px rgba(0,245,255,0.4);
}

.step-check { color: var(--neon-green); }
.step-spinner {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--neon-cyan);
  animation: pulse-glow 0.8s ease-in-out infinite;
}
.step-num { color: var(--text-dim); }

.step-label {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--text-secondary);
}
.step-item.active .step-label { color: var(--neon-cyan); }

/* ── Data stream ────────────────────────────────────────── */
.data-stream {
  width: 100%;
  background: rgba(0,245,255,0.02);
  border: 1px solid var(--border-cyan);
  border-radius: 6px;
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  overflow: hidden;
  max-height: 130px;
}

.stream-line {
  font-family: var(--font-mono);
  font-size: 0.68rem;
  color: var(--neon-green);
  opacity: 0;
  animation: slide-up 0.4s ease forwards;
}
</style>
