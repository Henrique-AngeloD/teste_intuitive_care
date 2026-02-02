<script setup>
import { onMounted, ref, watch } from 'vue'
import { useOperadorasStore } from '@/stores/operadoras'
import UfChart from '@/components/UfChart.vue'

const store = useOperadorasStore()
const searchQuery = ref('')

const formatCurrency = (value) => {
  if (value === null || value === undefined) return 'R$ 0,00'
  return new Number(value).toLocaleString('pt-BR', {
    style: 'currency',
    currency: 'BRL'
  })
}

const handleSearch = () => {
  store.fetchOperadoras(1, searchQuery.value)
}

watch(searchQuery, (newVal) => {
  if (newVal === '') handleSearch()
})

onMounted(() => {
  store.fetchOperadoras(1)
  store.fetchEstatisticas()
})

const changePage = (newPage) => {
  if (newPage >= 1 && newPage <= store.total_pages) {
    store.fetchOperadoras(newPage, searchQuery.value)
  }
}
</script>

<template>
  <main class="container">
    <h1>Dashboard de Operadoras</h1>

    <section v-if="store.estatisticas" class="stats-section">
      <div class="summary-cards">
        <div class="card">
          <h3>Total de Despesas</h3>
          <p>{{ formatCurrency(store.estatisticas.total_despesas) }}</p>
        </div>
        <div class="card">
          <h3>Média Geral</h3>
          <p>{{ formatCurrency(store.estatisticas.media_geral) }}</p>
        </div>
      </div>

      
        <div class="chart-box">
          <h2>Distribuição de Despesas por UF</h2>
          <UfChart :data="store.estatisticas.distribuicao_uf" />
        </div>

        <div class="top-five-box">
          <h2>Top 5 Operadoras (Gasto Total)</h2>
          <ul class="top-list">
            <li v-for="(op, index) in store.estatisticas.top_5_operadoras" :key="index">
              <span class="rank">{{ index + 1 }}º</span>
              <span class="name">{{ op.razao_social }}</span>
              <span class="val">{{ formatCurrency(op.valor_total) }}</span>
            </li>
          </ul>
        </div>
      
    </section>
    <div v-else class="loading">Carregando estatísticas...</div>

    <hr />

    <h1>Listagem Geral</h1>

    <div class="search-box">
      <input 
        v-model="searchQuery" 
        type="text" 
        placeholder="Buscar por Razão Social ou CNPJ..."
        @keyup.enter="handleSearch"
      />
      <button @click="handleSearch">Pesquisar</button>
    </div>

    <div v-if="store.loading" class="loading">Carregando lista...</div>

    <div v-else>
      <table class="operadoras-table">
        <thead>
          <tr>
            <th>CNPJ</th>
            <th>Razão Social</th>
            <th>UF</th>
            <th>Ações</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="op in store.operadoras" :key="op.cnpj">
            <td>{{ op.cnpj }}</td>
            <td>{{ op.razao_social }}</td>
            <td>{{ op.uf }}</td>
            <td>
              <router-link :to="`/operadora/${op.cnpj}`" class="btn-detail">
                Detalhes
              </router-link>
            </td>
          </tr>
        </tbody>
      </table>

      <div class="pagination">
        <button @click="changePage(store.currentPage - 1)" :disabled="store.currentPage === 1">
          Anterior
        </button>
        <span>Página {{ store.currentPage }} de {{ store.total_pages }}</span>
        <button @click="changePage(store.currentPage + 1)" :disabled="store.currentPage === store.total_pages">
          Próxima
        </button>
      </div>
    </div>
  </main>
</template>

<style scoped>
.container { max-width: 1100px; margin: 0 auto; padding: 20px; font-family: sans-serif; }

.summary-cards { display: flex; gap: 20px; margin-bottom: 25px; }
.card { 
  flex: 1; 
  background: #42b983; 
  color: white; 
  padding: 20px; 
  border-radius: 8px; 
  text-align: center;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.card h3 { margin: 0; font-size: 0.9rem; text-transform: uppercase; }
.card p { margin: 10px 0 0; font-size: 1.6rem; font-weight: bold; }

.dashboard-grid { display: grid; grid-template-columns: 2fr 1fr; gap: 20px; margin-bottom: 30px; align-items: start; }
.chart-box, .top-five-box { background: white; padding: 15px; border-radius: 8px; border: 1px solid #eee; }

.top-list { list-style: none; padding: 0; margin-top: 15px; }
.top-list li { 
  display: flex; 
  justify-content: space-between; 
  padding: 10px 0; 
  border-bottom: 1px solid #f0f0f0;
  font-size: 0.85rem;
}
.rank { font-weight: bold; color: #42b983; margin-right: 8px; }
.name { flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; padding-right: 10px; }
.val { font-weight: bold; }

.search-box { margin-bottom: 20px; display: flex; gap: 10px; }
.search-box input { flex: 1; padding: 10px; border: 1px solid #ccc; border-radius: 4px; }
.operadoras-table { width: 100%; border-collapse: collapse; }
.operadoras-table th, .operadoras-table td { border: 1px solid #eee; padding: 12px; text-align: left; }
.operadoras-table th { background: #fafafa; }
.btn-detail { color: #42b983; text-decoration: none; font-weight: bold; }
.pagination { margin-top: 20px; display: flex; justify-content: center; align-items: center; gap: 15px; }
.loading { text-align: center; padding: 20px; color: #666; }
</style>