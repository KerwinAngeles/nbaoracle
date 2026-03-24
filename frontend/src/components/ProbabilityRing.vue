<template>
  <div class="prob-ring-wrap">
    <svg class="prob-svg" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" :stop-color="colorStart" />
          <stop offset="100%" :stop-color="colorEnd" />
        </linearGradient>
        <filter id="neonBlur">
          <feGaussianBlur stdDeviation="3" result="blur" />
          <feComposite in="SourceGraphic" in2="blur" operator="over" />
        </filter>
      </defs>

      <!-- Background ring -->
      <circle
        cx="100" cy="100" r="82"
        fill="none"
        stroke="rgba(0,245,255,0.08)"
        stroke-width="12"
      />

      <!-- Secondary tick marks -->
      <g opacity="0.2">
        <line v-for="t in 20" :key="t"
          :x1="100 + 92 * Math.cos((t/20 * 360 - 90) * Math.PI/180)"
          :y1="100 + 92 * Math.sin((t/20 * 360 - 90) * Math.PI/180)"
          :x2="100 + 98 * Math.cos((t/20 * 360 - 90) * Math.PI/180)"
          :y2="100 + 98 * Math.sin((t/20 * 360 - 90) * Math.PI/180)"
          stroke="rgba(0,245,255,0.5)"
          stroke-width="1"
        />
      </g>

      <!-- Glow ring (blurred) -->
      <circle
        cx="100" cy="100" r="82"
        fill="none"
        :stroke="colorEnd"
        stroke-width="14"
        stroke-dasharray="515"
        :stroke-dashoffset="dashOffset"
        stroke-linecap="round"
        transform="rotate(-90 100 100)"
        opacity="0.35"
        filter="url(#neonBlur)"
      />

      <!-- Main progress ring -->
      <circle
        cx="100" cy="100" r="82"
        fill="none"
        stroke="url(#ringGrad)"
        stroke-width="10"
        stroke-dasharray="515"
        :stroke-dashoffset="dashOffset"
        stroke-linecap="round"
        transform="rotate(-90 100 100)"
        class="progress-path"
      />

      <!-- Leading dot -->
      <circle
        :cx="dotX"
        :cy="dotY"
        r="6"
        :fill="colorEnd"
        :style="{ filter: `drop-shadow(0 0 8px ${colorEnd})` }"
      />

      <!-- Center content -->
      <text x="100" y="82" text-anchor="middle" class="center-pct" :fill="colorEnd">
        {{ displayPct }}%
      </text>
      <text x="100" y="100" text-anchor="middle" class="center-label" fill="rgba(180,220,255,0.5)">
        CHAMPIONSHIP
      </text>
      <text x="100" y="115" text-anchor="middle" class="center-label" fill="rgba(180,220,255,0.5)">
        PROBABILITY
      </text>
      <text x="100" y="138" text-anchor="middle" class="center-tier" :fill="colorEnd">
        {{ tier }}
      </text>
      <text x="100" y="155" text-anchor="middle" class="center-emoji">
        {{ emoji }}
      </text>
    </svg>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'

const props = defineProps({
  probability: { type: Number, default: 0 },
  tier:        { type: String, default: '' },
  emoji:       { type: String, default: '🏀' },
})

const CIRCUMFERENCE = 515 // 2π * 82
const displayPct    = ref(0)

const ringAngle = computed(() => (displayPct.value / 100) * 360 - 90)
const dotX = computed(() => 100 + 82 * Math.cos(ringAngle.value * Math.PI / 180))
const dotY = computed(() => 100 + 82 * Math.sin(ringAngle.value * Math.PI / 180))
const dashOffset = computed(() => CIRCUMFERENCE * (1 - displayPct.value / 100))

const colorStart = computed(() => {
  const p = displayPct.value
  if (p < 25) return '#ff3366'
  if (p < 50) return '#ff6b00'
  if (p < 70) return '#ffd700'
  if (p < 85) return '#00f5ff'
  return '#00ff88'
})
const colorEnd = computed(() => {
  const p = displayPct.value
  if (p < 25) return '#ff3366'
  if (p < 50) return '#ff8c00'
  if (p < 70) return '#ffd700'
  if (p < 85) return '#00f5ff'
  return '#00ff88'
})

// Animate counter on mount or value change
function animateTo(target) {
  const start = displayPct.value
  const duration = 1800
  const startTime = performance.now()

  function step(now) {
    const t = Math.min((now - startTime) / duration, 1)
    // Ease out cubic
    const eased = 1 - Math.pow(1 - t, 3)
    displayPct.value = Math.round(start + (target - start) * eased)
    if (t < 1) requestAnimationFrame(step)
  }
  requestAnimationFrame(step)
}

onMounted(() => animateTo(props.probability))
watch(() => props.probability, v => animateTo(v))
</script>

<style scoped>
.prob-ring-wrap {
  width: 100%;
  max-width: 240px;
  margin: 0 auto;
}

.prob-svg {
  width: 100%;
  height: auto;
  overflow: visible;
}

.progress-path {
  transition: stroke-dashoffset 0.05s linear;
}

.center-pct {
  font-family: 'Orbitron', monospace;
  font-size: 2.4rem;
  font-weight: 900;
  dominant-baseline: middle;
}

.center-label {
  font-family: 'Share Tech Mono', monospace;
  font-size: 0.5rem;
  letter-spacing: 0.15em;
  dominant-baseline: middle;
}

.center-tier {
  font-family: 'Orbitron', monospace;
  font-size: 0.55rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  dominant-baseline: middle;
}

.center-emoji {
  font-size: 1.2rem;
  dominant-baseline: middle;
}
</style>
