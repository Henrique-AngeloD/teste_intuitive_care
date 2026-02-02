import axios from 'axios'
import { defineStore } from 'pinia'

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api'
})

export const useOperadorasStore = defineStore('operadoras', {
  state: () => ({
    operadoras: [],
    total: 0,
    total_pages: 0,
    currentPage: 1,
    limit: 10,
    loading: false,
    estatisticas: null,
    currentOperadora: null,
    historico: [],
    loadingDetail: false
  }),

  actions: {
    async fetchOperadoras(page = 1, search = '') {
      this.loading = true
      try {
        const response = await api.get('/operadoras', {
          params: { page, limit: this.limit, q: search }
        })
        this.operadoras = response.data.data
        this.total = response.data.total
        this.total_pages = response.data.total_pages
        this.currentPage = response.data.page
      } catch (error) {
        console.error("Erro ao buscar operadoras:", error)
      } finally {
        this.loading = false
      }
    },

    async fetchEstatisticas() {
      try {
        const response = await api.get('/estatisticas')
        this.estatisticas = response.data
      } catch (error) {
        console.error("Erro ao buscar estatísticas:", error)
      }
    },

    async fetchDetail(cnpj) {
    this.loadingDetail = true
        try {
          const resOp = await api.get(`/operadoras/${cnpj}`)
          this.currentOperadora = resOp.data

          const resHist = await api.get(`/operadoras/${cnpj}/despesas`)
          this.historico = resHist.data
        } catch (error) {
          console.error("Erro ao carregar detalhes:", error)
          this.currentOperadora = null
        } finally {
          this.loadingDetail = false
        }
    }
  }
})