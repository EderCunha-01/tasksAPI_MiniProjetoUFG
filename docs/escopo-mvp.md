# Escopo — MVP: Micro-API de Tarefas (Priorização assistida por IA)

## Objetivo

Entregar uma micro-API RESTful para gestão de tarefas destinada a uso por equipes internas. O MVP fornece operações básicas de CRUD, pesquisa e filtros, documentação automática (OpenAPI) e uma funcionalidade inicial de sugestão de prioridade gerada por um serviço de IA (apenas sugestão, sem automação de mudanças).

## Público-alvo

Equipe de produto e times operacionais que necessitam organizar, priorizar e consultar tarefas internas sem interface de usuário complexa; integração por meio de chamadas HTTP/JSON.

## Escopo do MVP

- API RESTful para gerenciamento de tarefas (JSON over HTTP).
- Operações: criar, listar, recuperar, atualizar e excluir tarefas.
- Campos mínimos de uma tarefa: `id`, `title`, `description`, `status`, `priority`, `due_date`, `created_at`, `updated_at`, `assignee` (opcional).
- Prioridade assistida por IA: endpoint que recebe dados da tarefa e retorna uma sugestão de prioridade (LOW, MEDIUM, HIGH, CRITICAL).
- Armazenamento local em SQLite para persistência mínima.
- Documentação automática via Swagger/OpenAPI.
- Testes unitários básicos com `pytest` cobrindo os endpoints principais.

## Requisitos Funcionais (RF)

- RF-01: A API deve permitir criar uma nova tarefa via `POST /api/tasks` com validação dos campos obrigatórios.
- RF-02: A API deve permitir listar tarefas via `GET /api/tasks` com paginação simples (`limit`, `offset`).
- RF-03: A API deve permitir obter uma tarefa por ID via `GET /api/tasks/{id}`.
- RF-04: A API deve permitir atualizar campos de uma tarefa via `PUT /api/tasks/{id}` ou `PATCH /api/tasks/{id}`.
- RF-05: A API deve permitir excluir uma tarefa via `DELETE /api/tasks/{id}`.
- RF-06: A API deve expor um endpoint de sugestão de prioridade via `POST /api/tasks/{id}/suggest-priority` que retorna uma prioridade sugerida pela IA sem aplicar automaticamente a mudança.
- RF-07: A API deve suportar filtros na listagem por `status`, `priority` e `assignee` e ordenação por `due_date` e `priority`.
- RF-08: A API deve expor um endpoint de health-check `GET /api/health` que retorna status operacional.
- RF-09: Todos os endpoints devem retornar respostas em JSON com códigos HTTP apropriados (200, 201, 204, 400, 404, 500).
- RF-10: A API deve fornecer documentação OpenAPI disponível em `/docs`.

## Requisitos Não Funcionais (RNF)

- RNF-01: Tempo de resposta médio para endpoints CRUD deve ser < 200ms em ambiente de desenvolvimento local.
- RNF-02: A API deve ser configurável via variáveis de ambiente (DB URL, chave de IA, modo debug).
- RNF-03: Persistência mínima em SQLite; design compatível com migração para PostgreSQL.
- RNF-04: Logs estruturados (JSON) para as operações principais.
- RNF-05: Cobertura mínima de testes unitários de 60% nas rotas implementadas para o MVP.
- RNF-06: API deve retornar erros claros com payload JSON contendo `code` e `message`.
- RNF-07: O serviço de sugestão de prioridade deve ser implementado como integração desacoplada (cliente que chama API de IA externa), com timeout configurável.
- RNF-08: O código deve seguir padrões PEP8/Black e ser facilmente revisável.

## Fora do Escopo (para o MVP)

- Autenticação e autorização (OAuth, JWT) — acessos serão controlados por rede interna na fase inicial.
- Interface de usuário (front-end) e painéis de gestão.
- Integração com sistemas de notificação (email, Slack) e webhooks.
- Algoritmos complexos de priorização em produção; apenas sugestão via serviço de IA externo.
- Multi-tenancy e isolamento por organização.
- Escalonamento automático, balanceamento e infração de alta disponibilidade.
- Histórico completo de auditoria com versão por campo (apenas `created_at`/`updated_at` no MVP).
- Migração automática de banco de dados entre engines (será manual para MVP).

## Critérios de Aceitação

- Todos os requisitos funcionais listados (RF-01 a RF-10) implementados e cobertos por testes unitários básicos.
- Endpoint de sugestão de prioridade retorna valor coerente em > 90% dos casos nos testes simulados (mock do serviço de IA).
- Documentação OpenAPI acessível em `/docs` e endpoints testáveis via Swagger UI.
- Repositório com instruções para executar localmente e arquivo `.env.example` contendo variáveis de ambiente necessárias.

## Entregáveis

- `docs/escopo-mvp.md` (este documento).
- Implementação dos endpoints em `app/` com testes em `tests/`.
- `requirements.txt` atualizado e `README.md` com instruções de execução.

## Observações Operacionais

- Serviço de IA deve ser chamado por timeout e com tratamento de exceções; falhas no serviço de IA não devem impedir operações CRUD básicas.
- Para desenvolvimentos locais, utilizar chaves de API de teste ou mocks para o componente de IA.

---

Documento técnico de escopo para orientar implementação do MVP. Para ajustes de prioridade ou definição de novas funcionalidades, registrar mudança no roadmap do projeto.