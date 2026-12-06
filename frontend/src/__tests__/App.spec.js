import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'

import App from '@/App.vue'
import { routes } from '@/router'

describe('App', () => {
  it('monta com o cabeçalho e renderiza a tela de login em "/"', async () => {
    const router = createRouter({ history: createMemoryHistory(), routes })
    router.push('/')
    await router.isReady()

    const wrapper = mount(App, { global: { plugins: [router] } })

    expect(wrapper.find('header').text()).toContain('Cadastro de Usuários')
    expect(wrapper.find('main h2').text()).toBe('Login')
  })
})
