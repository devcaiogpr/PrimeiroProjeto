# Projeto: CRUD de Usuários (login)

## Contexto
Projeto de aprendizado. O dono (Caio) é engenheiro de dados sênior (SQL, Python, Azure/Databricks),
com background web antigo (PHP 5 + Apache + AJAX). Forte em dados; precisa de explicação em:
Vue, Docker, Git moderno, DevOps, arquitetura de APIs.

## Modo de trabalho (importante)
- Antes de cada fase, proponha um plano (plan mode) e espere aprovação.
- Passos pequenos, um tema por vez. Entregue cada passo pronto para um commit lógico; quem commita sou eu.
- Ao fim de cada passo: explique em até ~10 linhas o que foi feito e por quê. Quando houver paralelo
  com PHP 5 / AJAX / Apache, cite o paralelo.
- Se discordar de uma decisão ou enxergar risco, diga ANTES de implementar.
- Peça confirmação antes de: apagar arquivos/pastas, dropar banco, instalar algo global.
- Rode testes e lint antes de dizer que um passo terminou e mostre o resultado.

## Stack
- Backend: Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2.0 (síncrono), Alembic, SQLite, Pytest, Ruff, uv,
  pwdlib[argon2] (hash de senha; passlib não é usado)
- Frontend: Vue 3 (Composition API, `<script setup>`), Vite, Vue Router, `fetch`. JavaScript puro (sem TypeScript por ora), sem Pinia por ora
- Portas: API 8000, front 5173 (Vite com `strictPort: true`: se a 5173 estiver ocupada, falha em vez de
  subir em outra porta).
- CORS: o backend libera as duas origens do front, http://localhost:5173 e http://127.0.0.1:5173
  (lista em `CORS_ORIGINS`, ver `backend/.env.example`); qualquer outra origem é recusada.

## Estrutura (monorepo)
Estrutura alvo; cada pasta nasce no passo em que é usada.
```
backend/
  app/
    main.py          # cria o FastAPI, inclui routers, CORS
    core/config.py   # pydantic-settings, lê .env
    db/session.py    # engine, SessionLocal, get_db
    models/          # SQLAlchemy
    schemas/         # Pydantic (Create / Update / Read separados)
    routers/         # endpoints finos
    services/        # regras de negócio (hash de senha, unicidade de login)
    scripts/         # seed do primeiro usuário
  alembic/
  tests/
  pyproject.toml
  .env.example       # .env local fica em backend/ (fora do Git)
frontend/            # Vue 3 + Vite (create-vue); detalhes em frontend/CLAUDE.md
  src/
    main.js          # cria o app Vue e instala o router
    App.vue          # cabeçalho + <RouterView />
    config.js        # API_URL (lê VITE_API_URL)
    router/index.js  # rotas
    views/           # uma view por tela
    __tests__/       # Vitest
  index.html
  vite.config.js     # porta 5173 (strictPort), alias @ -> src
  package.json
  .env.example       # .env / .env.local ficam em frontend/ (fora do Git)
  CLAUDE.md
CLAUDE.md
```

## Modelo de dados — tabela `usuario`
| Coluna | Tipo | Regra |
|---|---|---|
| id | VARCHAR(36) | PK, UUID4 gerado no backend |
| nome | VARCHAR(120) | obrigatório |
| login | VARCHAR(60) | obrigatório, ÚNICO |
| senha_hash | VARCHAR(255) | hash Argon2; NUNCA guardar senha em texto puro |
| data_atualizacao | DATETIME | UTC, atualizada a cada alteração |

## API
| Método | Rota | Resposta |
|---|---|---|
| POST | /auth/login | 200 se login/senha válidos, 401 se não |
| GET | /usuarios | 200 lista |
| GET | /usuarios/{id} | 200 / 404 |
| POST | /usuarios | 201 / 409 (login duplicado) / 422 |
| PUT | /usuarios/{id} | 200 / 404 / 409; senha opcional (vazia = mantém) |
| DELETE | /usuarios/{id} | 204 / 404 |

Telas: /login, /usuarios (listagem + botão "Novo"), /usuarios/novo, /usuarios/:id/editar,
confirmação de exclusão (tela ou modal, decidir na Fase 2).

### Contrato de erros
| Status | Corpo | Quando |
|---|---|---|
| 401 | `{"detail": "Login ou senha inválidos"}` | /auth/login: idêntico para login inexistente, malformado e senha errada |
| 404 | `{"detail": "Usuário não encontrado"}` | id inexistente |
| 409 | `{"detail": "Login já existe"}` | login (normalizado) já usado por outro usuário |
| 422 | `{"detail": [{"type", "loc", "msg", ...}]}` | formato padrão do FastAPI, SEM o campo `input` (handler em `main.py`) |

A listagem `GET /usuarios` ordena por `lower(nome)` e depois por `login`.

## Convenções
- Nomes de domínio em português (`usuario`, `login`, `senha`); infraestrutura e termos técnicos em inglês.
- Schemas de resposta NUNCA incluem senha nem hash.
- Models via `Mapped[...]` / `mapped_column`. Sessão por request com `Depends(get_db)`.
- Nos endpoints, declarar dependências como `Annotated[Session, Depends(get_db)]` (evita o B008 do Ruff).
- Schema do banco só muda por migration Alembic (nada de `create_all`). No `env.py`, usar `render_as_batch=True` (SQLite).
- Configuração por `.env` (commitar só `.env.example`). Arquivo `.db` fora do Git.
- Camadas: services (`app/services/`) recebem a `Session` e objetos de schema, levantam exceções de
  domínio (`app/services/erros.py`) e NUNCA importam FastAPI. Routers são finos: chamam o service e
  traduzem a exceção em `HTTPException` com `raise ... from None` (B904).
- Unicidade do login garantida pelo UNIQUE do banco: `IntegrityError` no commit → rollback →
  `LoginJaExisteError`. Sem SELECT prévio (evita race condition).
- Endpoints síncronos (`def`, não `async def`): Session do SQLAlchemy e Argon2 são bloqueantes, e o
  FastAPI roda `def` num threadpool sem travar o event loop.
- `/auth/login`: login inexistente verifica a senha contra um hash fictício (mesmo custo de tempo);
  após login válido, `precisa_rehash` True regrava o hash.
- Testes: pytest + TestClient. A fixture `client` sobrescreve `get_db` com a `db_session` do teste
  (e remove o override ao final). Cobrir sucesso e erros de cada endpoint.
- Testes de banco usam a fixture `db_session` (SQLite em memória, `StaticPool`, um banco por teste) e o schema
  vem das migrations (`command.upgrade` com conexão injetada no `env.py`), nunca de `create_all`.
- Datas: colunas de data/hora usam `app.db.types.UTCDateTime`. O SQLite não guarda fuso: o TypeDecorator
  converte para UTC na escrita (recusa datetime sem fuso) e devolve datetime com `tzinfo=UTC` na leitura.
  Valor "agora": `app.db.types.utcnow()`. Na migration, o tipo fica como `sa.DateTime(timezone=True)`
  (o autogenerate gera `app.db.types.UTCDateTime`, que precisa ser trocado à mão).
- Login: normalizado no schema por `app.schemas.normalizar_login` (strip + minúsculas), fonte ÚNICA da
  regra. Services e seed recebem objetos de schema, nunca strings cruas. Formato: 3 a 60 caracteres,
  `^[a-z0-9._-]+$`.
- Senha: 8 a 128 caracteres, SEM strip e sem regras de composição. No `UsuarioUpdate`, senha ausente ou
  `""` vira `None` (= mantém). No `LoginRequest` a senha só exige 1 a 128 e o login é apenas normalizado,
  sem checar formato (login inexistente e malformado devem dar a mesma resposta).
  Schemas de entrada usam `extra="forbid"`, `hide_input_in_errors=True` e senha com `repr=False`.
- Hash de senha: só via `app.services.seguranca` (`hash_senha`, `verificar_senha`, `precisa_rehash`),
  Argon2id com os parâmetros padrão da pwdlib. `verificar_senha` devolve False para hash inválido.
- `DATABASE_URL`: caminho SQLite relativo é resolvido a partir de `backend/` (ex.: `sqlite:///app.db`).
  Absoluto no Windows: `sqlite:///C:/pasta/app.db`. A URL vem de `settings`, nunca do `alembic.ini`.

## Git (controlado por mim)
- Eu crio e troco de branch, faço add, commit e push manualmente. A branch ativa é a branch de trabalho:
  edite os arquivos nela e nunca troque de branch.
- Se a branch ativa for `main`, pare e me avise antes de editar qualquer arquivo.
- Só use git para leitura: `git status`, `git diff`, `git log`, `git show`.
  Nunca execute comandos que alterem estado (add, commit, push, pull, switch, checkout, branch, merge,
  rebase, reset, stash, restore, clean, tag).
- Ao fim de cada passo, diga quais arquivos mudaram e sugira a mensagem de commit
  (Conventional Commits, em português) para eu usar. Não execute o commit.
- Convenções do repositório (para quando eu fizer): branch principal `main`, uma branch por fase
  (`fase-N-nome`), Conventional Commits, merge via PR na `main`.

## Comandos (atualizar conforme criarmos)
### Backend
Sempre executados a partir de `backend/`.
```
cd backend
uv sync
uv run fastapi dev app/main.py     # API em :8000, docs em /docs
uv run pytest
uv run ruff check . && uv run ruff format .
uv run alembic upgrade head                                  # aplica migrations
uv run alembic revision --autogenerate -m "descricao"        # nova migration (revisar à mão!)
uv run alembic downgrade -1                                  # desfaz a última (base = desfaz todas)
uv run alembic check                                         # models x banco sem diferenças?
uv run alembic current ; uv run alembic history              # revisão atual / histórico
uv run alembic upgrade head --sql                            # só mostra o SQL (offline)
```
Para testar migrations sem tocar no `app.db` (PowerShell):
`$env:DATABASE_URL = "sqlite:///C:/caminho/temp.db"; uv run alembic upgrade head`

### Frontend
Sempre executados a partir de `frontend/`.
```
cd frontend
npm install
npm run dev                  # front em :5173 (falha se a porta estiver ocupada)
npm run test:unit -- --run   # Vitest uma vez (sem --run fica em watch)
npm run lint                 # Oxlint + ESLint (com --fix)
npm run format               # Prettier em src/
npm run build                # gera dist/
```

## Limitações conhecidas (intencionais, Fase 1)
- /auth/login não emite token; as rotas de CRUD ficam abertas. Temporário: autenticação real (JWT) entra depois.
- Banco vazio = ninguém loga. O primeiro usuário vem de um script de seed (`app/scripts/seed.py`).
- Sem rate limit nem bloqueio por tentativas no /auth/login (força bruta possível).
- Sem paginação em `GET /usuarios`.
- Ordenação da listagem: `lower()` do SQLite só trata ASCII, então nomes com acento ficam fora de ordem
  (ex.: "Álvaro" depois de "Zé").
