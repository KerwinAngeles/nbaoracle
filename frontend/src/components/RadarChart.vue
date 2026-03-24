<template>
  <div class="radar-wrap">
    <Radar :data="chartData" :options="chartOptions" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Radar } from 'vue-chartjs'
import {
  Chart as ChartJS,
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend,
} from 'chart.js'

ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend)

const props = defineProps({
  scores: {
    type: Object,
    default: () => ({
      offense: 50, defense: 50, starPower: 50,
      consistency: 50, depth: 50, clutch: 50,
    }),
  },
  color: { type: String, default: '#00f5ff' },
})

const chartData = computed(() => ({
  labels: ['OFFENSE', 'DEFENSE', 'STAR POWER', 'CONSISTENCY', 'DEPTH', 'CLUTCH'],
  datasets: [{
    label: 'Team Rating',
    data: [
      props.scores.offense,
      props.scores.defense,
      props.scores.starPower,
      props.scores.consistency,
      props.scores.depth,
      props.scores.clutch,
    ],
    backgroundColor: `${props.color}20`,
    borderColor: props.color,
    borderWidth: 2,
    pointBackgroundColor: props.color,
    pointBorderColor: props.color,
    pointBorderWidth: 0,
    pointRadius: 5,
    pointHoverRadius: 8,
    pointHoverBackgroundColor: '#fff',
    fill: true,
  }],
}))

const chartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: true,
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: 'rgba(1,8,16,0.9)',
      borderColor: props.color,
      borderWidth: 1,
      titleColor: props.color,
      bodyColor: '#e0f4ff',
      titleFont: { family: 'Orbitron', size: 11 },
      bodyFont: { family: 'Share Tech Mono', size: 12 },
      callbacks: {
        label: ctx => `  ${ctx.parsed.r} / 100`,
      },
    },
  },
  scales: {
    r: {
      min: 0,
      max: 100,
      beginAtZero: true,
      grid: {
        color: 'rgba(0,245,255,0.1)',
        lineWidth: 1,
      },
      angleLines: {
        color: 'rgba(0,245,255,0.15)',
        lineWidth: 1,
      },
      ticks: {
        display: false,
        stepSize: 25,
      },
      pointLabels: {
        color: 'rgba(180,220,255,0.7)',
        font: { family: 'Share Tech Mono', size: 10 },
        padding: 8,
      },
    },
  },
}))
</script>

<style scoped>
.radar-wrap {
  width: 100%;
  max-width: 320px;
  margin: 0 auto;
}
</style>
