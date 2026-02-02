<script setup>
import { onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useOperadorasStore } from '@/stores/operadoras'
import { Line } from 'vue-chartjs'
import { 
  Chart as ChartJS, Title, Tooltip, Legend, LineElement, PointElement, CategoryScale, LinearScale 
} from 'chart.js'

ChartJS.register(Title, Tooltip, Legend, LineElement, PointElement, CategoryScale, LinearScale)

const route = useRoute()
const store = useOperadorasStore()

onMounted(() => {
  store.fetchDetail(route.params.cnpj)
})

const chartData = computed(() => ({
  labels: store.historico.map(h => new Date(h.data_referencia).toLocaleDateString('pt-BR', { year: 'numeric', month: '2-digit' })),
  datasets: [{
    label: 'Despesas por Trimestre (R$)',
    borderColor: '#42b983',
    backgroundColor: '#42b983',
    data: store.historico.map(h => h.valor_despesas),
    tension: 0.1
  }]
}))
</script>

<template>
  <div class="container">
    <router-link to="/" class="back-link">Voltar para a lista</router-link>

    <div v-if="store.loadingDetail" class="loading">Carregando detalhes...</div>

    <div v-else-if="store.currentOperadora">
      <h1>{{ store.currentOperadora.razao_social }}</h1>
      
      <div class="info-grid">
        <div class="card"><strong>CNPJ:</strong> {{ store.currentOperadora.cnpj }}</div>
        <div class="card"><strong>Registro ANS:</strong> {{ store.currentOperadora.registro_ans }}</div>
        <div class="card"><strong>UF:</strong> {{ store.currentOperadora.uf }}</div>
        <div class="card"><strong>Modalidade:</strong> {{ store.currentOperadora.modalidade }}</div>
      </div>

      <section class="chart-section" v-if="store.historico.length">
        <h2>Histórico de Despesas</h2>
        <div class="chart-wrapper">
          <Line :data="chartData" :options="{ responsive: true, maintainAspectRatio: false }" />
        </div>
      </section>
      <div v-else class="no-data">Sem dados históricos disponíveis.</div>
    </div>
  </div>
</template>

<style scoped>
.container { max-width: 1000px; margin: 0 auto; padding: 20px; font-family: sans-serif; }
.back-link { display: inline-block; margin-bottom: 20px; color: #42b983; text-decoration: none; font-weight: bold; }
.info-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 30px; }
.card { background: #f9f9f9; padding: 15px; border-radius: 8px; border: 1px solid #eee; }
.chart-section { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
.chart-wrapper { height: 350px; }
.loading { text-align: center; padding: 50px; font-size: 1.2rem; }
</style>