import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import DetalhamentoView from '../views/DetalhamentoView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/operadora/:cnpj', // O :cnpj indica um parâmetro dinâmico
      name: 'detalhe',
      component: DetalhamentoView,
    },
  ],
})

export default router
