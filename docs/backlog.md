# Backlog Mínimo — MVP (checklist)

Documento: backlog mínimo organizado por releases. IDs: `RF-xx` = Requisito Funcional, `RT-xx` = Requisito Técnico.

## Release 1 — Core (entrega mínima funcional)

- [ ] RF-01: CRUD de tarefas (`POST /api/tasks`, `GET /api/tasks`, `GET /api/tasks/{id}`, `PUT/PATCH /api/tasks/{id}`, `DELETE /api/tasks/{id}`)
  - Critérios de aceite: respostas JSON corretas; status codes 201/200/204/404; validação de campos obrigatórios.
- [ ] RF-02: Listagem com paginação e filtros básicos (`limit`, `offset`, `status`, `priority`, `assignee`)
  - Critérios de aceite: parâmetros funcionam, resultados consistentes e documentados em OpenAPI.
- [ ] RF-03: Health-check (`GET /api/health`)
  - Critérios de aceite: retorna estado `ok` e versão do serviço.
- [ ] RT-01: Projeto inicial e configuração (FastAPI + Uvicorn, layout `app/`, `requirements.txt`, `.env.example`)
  - Critérios de aceite: app inicia localmente com `uvicorn app.main:app --reload` e arquivos de configuração presentes.
- [ ] RT-02: Persistência SQLite com modelos básicos (migrations opcionais)
  - Critérios de aceite: tarefas persistem entre reinícios locais; esquema mínimo com campos requeridos.
- [ ] RF-04: Endpoint de sugestão de prioridade (integração mockável) `POST /api/tasks/{id}/suggest-priority`
  - Critérios de aceite: retorna prioridade sugerida (LOW|MEDIUM|HIGH|CRITICAL); não altera dado persistido automaticamente.

## Release 2 — Qualidade (estabilidade e testes)

- [ ] RT-03: Testes unitários para endpoints principais (cobertura mínima 60%)
  - Critérios de aceite: suite `pytest` executa com sucesso, cobertura reportada >= 60% nas rotas implementadas.
- [ ] RT-04: Logs estruturados (JSON) e tratamento de erros consistente
  - Critérios de aceite: erros retornam payload com `code` e `message`; logs principais em formato JSON.
- [ ] RT-05: Configuração de timeouts e retries para integração com serviço de IA (configurável via env)
  - Critérios de aceite: timeout aplicável, falha na IA não impacta operações CRUD.
- [ ] RF-05: Filtros avançados e ordenação (por `due_date`, `priority`)
  - Critérios de aceite: ordenação e filtros combináveis funcionam e são testados.
- [ ] RT-06: Linter e formatação (PEP8/Black) integrados ao fluxo de desenvolvimento
  - Critérios de aceite: código formatado; CI local (scripts) para checagem.

## Release 3 — Entrega Final (pré-produção)

- [ ] RT-07: Preparação para migração para PostgreSQL (configuração de database URL, scripts de migração)
  - Critérios de aceite: ambiente local pode ser configurado para PostgreSQL sem mudanças de código significativas.
- [ ] RF-06: Documentação finalizada (OpenAPI + exemplos de payloads e cURL)
  - Critérios de aceite: `/docs` contém exemplos testáveis para todos os endpoints do MVP.
- [ ] RT-08: Definição de variáveis de ambiente essenciais e `.env.example` atualizado
  - Critérios de aceite: arquivo contém DB URL, IA API key, LOG_LEVEL e TIMEOUT_DEFAULT.
- [ ] RT-09: Checklist de deploy (passos para deploy em ambiente interno)
  - Critérios de aceite: documento com passos claros para deploy e rollback.

## Notas

- Itens podem ser quebrados em subtarefas durante planejamento de sprint.
- IDs podem ser remanejados; manter rastreabilidade entre `docs/escopo-mvp.md` e este backlog.
