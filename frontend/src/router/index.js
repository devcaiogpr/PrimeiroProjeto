import { createRouter, createWebHistory } from 'vue-router'

import LoginView from '@/views/LoginView.vue'
import NaoEncontradoView from '@/views/NaoEncontradoView.vue'
import UsuarioEditarView from '@/views/UsuarioEditarView.vue'
import UsuarioNovoView from '@/views/UsuarioNovoView.vue'
import UsuariosListaView from '@/views/UsuariosListaView.vue'

// Exportado separadamente para os testes montarem um router com createMemoryHistory.
export const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', name: 'login', component: LoginView },
  { path: '/usuarios', name: 'usuarios', component: UsuariosListaView },
  { path: '/usuarios/novo', name: 'usuario-novo', component: UsuarioNovoView },
  { path: '/usuarios/:id/editar', name: 'usuario-editar', component: UsuarioEditarView },
  // Catch-all: qualquer caminho não reconhecido acima.
  { path: '/:pathMatch(.*)*', name: 'nao-encontrado', component: NaoEncontradoView },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

export default router
