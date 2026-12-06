import { describe, it, expect } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { routes } from '@/router'
import LoginView from '@/views/LoginView.vue'
import NaoEncontradoView from '@/views/NaoEncontradoView.vue'
import UsuarioEditarView from '@/views/UsuarioEditarView.vue'
import UsuarioNovoView from '@/views/UsuarioNovoView.vue'
import UsuariosListaView from '@/views/UsuariosListaView.vue'

function novoRouter() {
  return createRouter({ history: createMemoryHistory(), routes })
}

describe('router', () => {
  it('redireciona "/" para /login', async () => {
    const router = novoRouter()
    await router.push('/')
    expect(router.currentRoute.value.name).toBe('login')
    expect(router.currentRoute.value.path).toBe('/login')
  })

  it.each([
    ['/login', 'login', LoginView],
    ['/usuarios', 'usuarios', UsuariosListaView],
    ['/usuarios/novo', 'usuario-novo', UsuarioNovoView],
    ['/usuarios/42/editar', 'usuario-editar', UsuarioEditarView],
  ])('%s resolve para a rota %s', (path, nome, view) => {
    const rota = novoRouter().resolve(path)
    expect(rota.name).toBe(nome)
    expect(rota.matched.at(-1).components.default).toBe(view)
  })

  it('/usuarios/:id/editar expõe o id como parâmetro', () => {
    const rota = novoRouter().resolve('/usuarios/abc-123/editar')
    expect(rota.params.id).toBe('abc-123')
  })

  it.each(['/qualquer/coisa', '/usuarios/42', '/usuarios/42/editar/extra'])(
    '%s cai na rota catch-all',
    (path) => {
      const rota = novoRouter().resolve(path)
      expect(rota.name).toBe('nao-encontrado')
      expect(rota.matched.at(-1).components.default).toBe(NaoEncontradoView)
    },
  )
})
