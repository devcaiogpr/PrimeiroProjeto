# Frontend: CRUD de Usuários

Complementa o `CLAUDE.md` da raiz (modo de trabalho, regras de Git, API e contrato de erros valem aqui).

## Stack (versões instaladas)
Projeto criado com `create-vue` 3.24.0 (`--router --vitest --eslint --prettier --bare`). Node 26.13.1, npm 11.20.0.
| Pacote | Versão | Papel |
|---|---|---|
| vue | 3.5.47 | framework (Composition API, `<script setup>`) |
| vue-router | 5.6.1 | rotas da SPA |
| vite | 8.4.1 | servidor de dev e build |
| vitest | 4.1.12 | testes unitários (ambiente jsdom) + @vue/test-utils |
| eslint | 10.16.0 | lint (com eslint-plugin-vue) |
| oxlint | 1.82.0 | lint rápido; o create-vue sempre o inclui junto do ESLint |
| prettier | 3.9.6 | formatação |

JavaScript puro (sem TypeScript), sem Pinia, sem JSX, sem testes E2E.

## Comandos (a partir de `frontend/`)
```
npm install
npm run dev                  # http://localhost:5173 (strictPort: falha se a porta estiver ocupada)
npm run test:unit -- --run   # Vitest uma vez; sem --run fica em watch
npm run lint                 # oxlint + eslint, ambos com --fix
npm run format               # prettier --write src/
npm run build                # gera dist/
```
Abra o front em `http://localhost:5173`. No Windows, `localhost` às vezes resolve para IPv6 (`::1`) e
`127.0.0.1:5173` pode não responder.

## Estrutura
```
frontend/
  index.html          # página única; o Vite injeta o JS
  vite.config.js      # porta 5173 + strictPort, alias @ -> src, plugins
  vitest.config.js    # reaproveita o vite.config + ambiente jsdom
  eslint.config.js  .oxlintrc.json  .prettierrc.json  jsconfig.json  .editorconfig
  .env.example        # VITE_API_URL (copie para .env / .env.local, fora do Git)
  public/             # arquivos servidos como estão (favicon)
  src/
    main.js           # createApp(App).use(router).mount('#app')
    App.vue           # cabeçalho + <RouterView />
    config.js         # API_URL
    router/index.js   # exporta `routes` (testes) e o `router` (createWebHistory)
    views/            # uma view por tela: LoginView, UsuariosListaView, UsuarioNovoView,
                      # UsuarioEditarView, NaoEncontradoView
    __tests__/        # *.spec.js (Vitest)
```

## Rotas
| Path | Nome | View |
|---|---|---|
| `/` | redireciona para `/login` | — |
| `/login` | `login` | LoginView |
| `/usuarios` | `usuarios` | UsuariosListaView |
| `/usuarios/novo` | `usuario-novo` | UsuarioNovoView |
| `/usuarios/:id/editar` | `usuario-editar` | UsuarioEditarView |
| `/:pathMatch(.*)*` | `nao-encontrado` | NaoEncontradoView |

## Convenções
- Componentes com Composition API e `<script setup>`; nada de Options API.
- Arquivos e nomes de componentes em PascalCase (`UsuarioNovoView.vue`); telas terminam em `View` e ficam em `src/views/`.
- Nomes de domínio em português (`usuario`, `login`, `senha`); termos técnicos em inglês.
- Nenhuma chamada `fetch` dentro de componentes: o acesso à API fica num módulo próprio (`src/api/`,
  criado quando houver a primeira chamada) e os componentes só chamam essas funções.
- A URL da API vem SÓ de `API_URL` (`src/config.js`): `VITE_API_URL || 'http://localhost:8000'`, sem barra no final.
- Variáveis `VITE_` são públicas (vão no bundle): nunca guardar segredo nelas.
- Imports internos pelo alias `@/` (ex.: `@/views/LoginView.vue`).
- Testes em `src/__tests__/`; para testar rotas, montar um router com `createMemoryHistory()` e o `routes` exportado.
- Rodar `npm run lint`, `npm run test:unit -- --run` e `npm run build` antes de dar um passo por concluído.

## Pendências conhecidas
- `npm audit`: 5 vulnerabilidades moderadas em `glob`/`minimatch`, que só chegam via `@vue/test-utils`
  (devDependency, fora do bundle). O `npm audit fix --force` faria downgrade do test-utils (breaking), por
  isso não foi aplicado. Reavaliar quando o test-utils publicar uma correção.
