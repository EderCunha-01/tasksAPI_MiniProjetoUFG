# Micro-API de Tarefas com Priorização Assistida por IA

[![Python 3.11](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/downloads/) [![FastAPI](https://img.shields.io/badge/FastAPI-0.104%2B-green)](https://fastapi.tiangolo.com/) [![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

**Micro-API RESTful escalável para gestão de tarefas com sugestão de prioridades assistida por IA.** Desenvolvida com FastAPI, oferece operações CRUD completas, paginação, filtros avançados e integração desacoplada com serviços de inteligência artificial.

## 🎯 Visão Geral

Este MVP fornece uma API robusta para equipes internas gerenciarem tarefas através de chamadas HTTP/JSON. Funcionalidades principais:

- ✅ **CRUD Completo**: criar, listar, obter, atualizar e excluir tarefas
- 📊 **Filtros & Paginação**: status, prioridade, assignee com limit/offset
- 🤖 **Sugestão de Prioridade por IA**: integração desacoplada com serviços externos
- 📚 **Documentação Automática**: Swagger UI em `/docs` e ReDoc em `/redoc`
- ⚡ **Persistência Local**: SQLite (compatível com migração para PostgreSQL)
- 🧪 **Testes Abrangentes**: 24+ testes com isolamento de dependências

## 📋 Pré-requisitos

- **Python 3.11+** ([download](https://www.python.org/downloads/))
- **pip** (gerenciador de pacotes)
- **Git** (opcional, para clonar repositório)

## 🚀 Instalação

### 1. Clonar repositório (ou extrair arquivos)

```bash
git clone <repository-url>
cd projeto-tasks-api
```

### 2. Criar ambiente virtual

**Windows (PowerShell/CMD):**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/macOS:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

Dependências principais:
- `fastapi==0.104.1` - Framework web assíncrono
- `uvicorn[standard]==0.24.0` - Servidor ASGI
- `pydantic==2.5.0` - Validação de dados
- `pytest==7.4.3` - Framework de testes

### 4. Configurar variáveis de ambiente (opcional)

Criar `.env` na raiz do projeto (copiar de `.env.example`):

```bash
# Copy template
cp .env.example .env

# Edit .env com suas configurações
```

**Variáveis disponíveis:**
```env
# Servidor
HOST=127.0.0.1
PORT=8000
DEBUG=true

# IA (Priority Advisor)
USE_LLM=false
LLM_TIMEOUT=5
LLM_API_KEY=your-api-key-here
LLM_MODEL=gpt-3.5-turbo

# Database
DATABASE_URL=sqlite:///./tasks.db

# Logging
LOG_LEVEL=INFO
```

## 🏃 Execução

### Modo Desenvolvimento (com reload automático)

```bash
uvicorn app.main:app --reload
```

Saída esperada:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Press CTRL+C to quit
INFO:     Started server process [1234]
INFO:     Application startup complete
```

Acesso imediato:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/health

### Modo Produção (sem reload)

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Com arquivo .env customizado

```bash
# Windows
$env:ENV_FILE=".env.prod"
uvicorn app.main:app --reload

# Linux/macOS
export ENV_FILE=".env.prod"
uvicorn app.main:app --reload
```

## 🧪 Testes

### Executar todos os testes

```bash
pytest
```

Saída exemplo:
```
============================= test session starts ==============================
platform win32 -- Python 3.14.4, pytest-7.4.3, pluggy-1.6.0
collected 24 items

tests/test_task_routes.py::TestCreateTask::test_create_task_returns_201 PASSED
tests/test_task_routes.py::TestListTasks::test_list_empty_tasks_returns_200 PASSED
...
========================== 24 passed in 0.88s ===========================
```

### Executar com cobertura

```bash
pytest --cov=app --cov-report=html
# Abrir htmlcov/index.html no navegador
```

### Executar teste específico

```bash
# Apenas testes de criação
pytest tests/test_task_routes.py::TestCreateTask -v

# Apenas testes de serviço
pytest tests/test_task_service.py -v
```

### Testes disponíveis

| Arquivo | Cobertura | Testes |
|---------|-----------|--------|
| `test_task_routes.py` | Rotas FastAPI | 24 (CRUD, filtros, isolamento) |
| `test_task_service.py` | Lógica de negócio | ~10 (business logic) |
| `test_priority_advisor.py` | Sugestão de IA | ~8 (heurística local) |

**Estratégia de isolamento:**
Cada teste recebe uma instância isolada de `TaskRepository` via dependency injection do FastAPI, garantindo estado limpo entre execuções.

```python
@pytest.fixture
def client(task_service):
    """Override dependency para cada teste"""
    def override_get_task_service():
        return task_service
    
    app.dependency_overrides[get_task_service] = override_get_task_service
    yield TestClient(app)
    app.dependency_overrides.clear()
```

## 📡 API - Documentação de Endpoints

### Health Check

```http
GET /api/health
```

**Resposta (200 OK):**
```json
{
  "status": "ok"
}
```

### Criar Tarefa

```http
POST /api/tasks
Content-Type: application/json

{
  "title": "Implementar autenticação",
  "description": "Adicionar JWT tokens",
  "status": "TODO",
  "priority": "HIGH",
  "due_date": "2026-05-15T18:00:00",
  "assignee": "João Silva"
}
```

**Resposta (201 Created):**
```json
{
  "id": 1,
  "title": "Implementar autenticação",
  "description": "Adicionar JWT tokens",
  "status": "TODO",
  "priority": "HIGH",
  "due_date": "2026-05-15T18:00:00",
  "assignee": "João Silva",
  "created_at": "2026-05-03T10:30:00",
  "updated_at": "2026-05-03T10:30:00"
}
```

**Campos:**
- `title` ✅ obrigatório, 1-255 caracteres
- `description` opcional, max 2000 caracteres
- `status` padrão: `TODO`, valores: `TODO|IN_PROGRESS|DONE`
- `priority` padrão: `MEDIUM`, valores: `LOW|MEDIUM|HIGH|CRITICAL`
- `due_date` opcional, formato ISO 8601
- `assignee` opcional, max 100 caracteres

### Listar Tarefas

```http
GET /api/tasks?limit=10&offset=0&status=TODO&priority=HIGH&assignee=João
```

**Parâmetros:**
- `limit` (default: 10, max: 100) - itens por página
- `offset` (default: 0) - página inicial
- `status` (opcional) - filtro por `TODO|IN_PROGRESS|DONE`
- `priority` (opcional) - filtro por `LOW|MEDIUM|HIGH|CRITICAL`
- `assignee` (opcional) - filtro por nome do responsável

**Resposta (200 OK):**
```json
{
  "items": [
    {
      "id": 1,
      "title": "Tarefa 1",
      "status": "TODO",
      "priority": "HIGH",
      "assignee": "João",
      "created_at": "2026-05-03T10:30:00",
      "updated_at": "2026-05-03T10:30:00"
    }
  ],
  "total": 1,
  "limit": 10,
  "offset": 0
}
```

### Obter Tarefa por ID

```http
GET /api/tasks/1
```

**Resposta (200 OK):**
```json
{
  "id": 1,
  "title": "Tarefa 1",
  "description": "Descrição completa",
  "status": "TODO",
  "priority": "HIGH",
  "due_date": "2026-05-15T18:00:00",
  "assignee": "João",
  "created_at": "2026-05-03T10:30:00",
  "updated_at": "2026-05-03T10:30:00"
}
```

**Erros:**
- `404 Not Found` - tarefa não existe

### Atualizar Tarefa

```http
PUT /api/tasks/1
Content-Type: application/json

{
  "status": "IN_PROGRESS",
  "priority": "CRITICAL"
}
```

**Resposta (200 OK):**
```json
{
  "id": 1,
  "title": "Tarefa 1",
  "status": "IN_PROGRESS",
  "priority": "CRITICAL",
  "updated_at": "2026-05-03T11:00:00"
}
```

**Campos atualizáveis:**
- `title`, `description`, `status`, `priority`, `due_date`, `assignee`

**Erros:**
- `404 Not Found` - tarefa não existe
- `422 Unprocessable Entity` - dados inválidos

### Deletar Tarefa

```http
DELETE /api/tasks/1
```

**Resposta (204 No Content):**
```
(sem corpo)
```

**Erros:**
- `404 Not Found` - tarefa não existe

### Sugestão de Prioridade (IA)

```http
POST /api/tasks/1/suggest-priority
```

**Resposta (200 OK):**
```json
{
  "task_id": 1,
  "current_priority": "MEDIUM",
  "suggested_priority": "HIGH",
  "reasoning": "Due date próximo e título contém palavra-chave 'crítico'"
}
```

**Fluxo:**
1. API busca tarefa por ID
2. Chama Priority Advisor com dados da tarefa
3. Advisor aplica heurística local ou chama IA externa
4. Retorna sugestão (não persiste automaticamente)
5. Cliente decide se aplica com `PUT /api/tasks/{id}`

**Erros:**
- `404 Not Found` - tarefa não existe
- `503 Service Unavailable` - serviço de IA indisponível (fallback para heurística local)

## 🏗️ Arquitetura

### Componentes

```
┌─────────────────────────────────────────────────────────────┐
│                       HTTP Clients                          │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│   🔌 API Layer (FastAPI Routes)                            │
│   - Validação de input (Pydantic)                          │
│   - HTTP response codes                                    │
│   - Dependency injection                                   │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│   ⚙️ Service Layer (Business Logic)                         │
│   - Orquestração de operações                              │
│   - Sugestão de prioridade                                 │
│   - Validações complexas                                   │
└──────────────────────────┬──────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
┌───────▼────────┐ ┌──────▼──────┐ ┌─────────▼────────┐
│ 💾 Repository  │ │ 🤖 Priority │ │ 📊 PriorityAdvisor
│ (Data Access)  │ │ Advisor      │ │ (IA Integration) │
└───────┬────────┘ │              │ └─────────┬────────┘
        │          └──────────────┘           │
┌───────▼────────┐                   ┌────────▼──────┐
│ 🗄️ SQLite      │                   │ ☁️ External   │
│ (Persistência) │                   │ IA Service    │
└────────────────┘                   └───────────────┘
```

### Padrões Implementados

| Padrão | Implementação | Benefício |
|--------|---------------|-----------|
| **Dependency Injection** | FastAPI `Depends()` | Testes com mock, desacoplamento |
| **Layered Architecture** | API → Service → Repository | Separação de responsabilidades |
| **Data Transfer Object (DTO)** | Pydantic models | Validação automática, documentação |
| **Service Locator** | Priority Advisor | Integração desacoplada com IA |
| **Repository Pattern** | TaskRepository | Abstração de persistência |

### Fluxo de Dados (Criar Tarefa)

```
Client
  │
  ├─ POST /api/tasks
  │
  ▼
API Layer (FastAPI)
  │
  ├─ Validação (Pydantic)
  ├─ Dependency Injection
  │
  ▼
Service Layer
  │
  ├─ Lógica de negócio
  │
  ▼
Repository Layer
  │
  ├─ CRUD em SQLite
  │
  ▼
Database (SQLite)
  │
  ├─ Insert task
  │
  ▼
Response JSON (201 Created)
```

## 📦 Estrutura de Pastas

```
projeto-tasks-api/
├── app/
│   ├── __init__.py
│   ├── main.py                    # Aplicação FastAPI
│   ├── api/
│   │   ├── __init__.py
│   │   └── task_routes.py         # Rotas CRUD
│   ├── models/
│   │   ├── __init__.py
│   │   └── task.py                # Modelos Pydantic
│   ├── services/
│   │   ├── __init__.py
│   │   ├── task_service.py        # Lógica de tarefas
│   │   └── priority_advisor.py    # Integração IA
│   └── repositories/
│       ├── __init__.py
│       └── task_repository.py     # Acesso a dados
├── tests/
│   ├── test_task_routes.py        # Testes de rotas (24 testes)
│   ├── test_task_service.py       # Testes de serviço
│   └── test_priority_advisor.py   # Testes de IA
├── docs/
│   ├── arquitetura.md             # Diagrama e fluxos
│   ├── escopo-mvp.md              # Requisitos (RF/RNF)
│   └── backlog.md                 # Checklist de tarefas
├── README.md                      # Este arquivo
├── requirements.txt               # Dependências
├── .env.example                   # Template de variáveis
└── tasks.db                       # SQLite (gerado em runtime)
```

## ⚙️ Configuração

### Variáveis de Ambiente

Criar `.env` na raiz do projeto:

```bash
# app/main.py e uvicorn
HOST=127.0.0.1
PORT=8000
DEBUG=true

# Priority Advisor (app/services/priority_advisor.py)
USE_LLM=false              # true para usar IA; false para heurística local
LLM_TIMEOUT=5              # Timeout em segundos
LLM_API_KEY=sk-...         # Sua chave API (ex: OpenAI)
LLM_MODEL=gpt-3.5-turbo    # Modelo a usar

# Database
DATABASE_URL=sqlite:///./tasks.db

# Logging
LOG_LEVEL=INFO
```

### Priority Advisor - Modos de Funcionamento

**Modo Local (Heurística):**
```python
# .env
USE_LLM=false
```
- Sem dependência externa
- Análise baseada em palavras-chave e due_date
- Instantâneo

**Modo IA Externo:**
```python
# .env
USE_LLM=true
LLM_API_KEY=sk-your-key
LLM_MODEL=gpt-3.5-turbo
LLM_TIMEOUT=5
```
- Requer chave de API (OpenAI, Anthropic, etc.)
- Análise contextual e inteligente
- Com timeout e tratamento de erro

Detalhes em [docs/arquitectura.md](docs/arquitetura.md).

## 🚫 Limitações do MVP

### Escopo Intencional

| Limitação | Justificativa | Roadmap |
|-----------|---------------|---------|
| **Sem Autenticação** | MVP interno, controle por rede | Release 2: JWT + OAuth2 |
| **SQLite apenas** | Persistência mínima para prototipagem | Release 3: PostgreSQL |
| **Sem Webhooks** | Integração assíncrona não planejada | Release 3: Filas + Celery |
| **Sem Auditoria completa** | Overhead desnecessário agora | Release 3: Event sourcing |
| **Sem Multi-tenancy** | Equipes pequenas/internas | Release 4: Isolamento por org |
| **IA sem persistência** | Sugestão apenas, não automação | Release 2: Histórico de sugestões |

### Constraints Técnicos

1. **Performance**: Não otimizado para > 10k tarefas
2. **Concorrência**: SQLite tem limitações (1 writer)
3. **Escalabilidade Horizontal**: Requer mudança para PostgreSQL
4. **Relatórios**: Sem agregações complexas ou BI

### Mitigações Actuais

```python
# timeout para IA - não bloqueia CRUD
@timeout(seconds=LLM_TIMEOUT)
def suggest_priority(task):
    ...

# Paginação obrigatória
GET /api/tasks?limit=100&offset=0  # Max 100 por página

# Índices em SQLite (otimizar queries)
CREATE INDEX idx_task_status ON tasks(status);
```

## 📈 Próximos Passos

### Release 2 (Qualidade & Features)
- [ ] Autenticação JWT simples
- [ ] Rate limiting (por IP/cliente)
- [ ] Testes de carga (locust)
- [ ] Ordenação por `due_date`, `priority`
- [ ] Histórico de sugestões de IA
- [ ] Logs estruturados em JSON
- [ ] CI/CD pipeline (GitHub Actions)

### Release 3 (Escalabilidade)
- [ ] Migração para PostgreSQL
- [ ] Docker + docker-compose
- [ ] Variáveis de ambiente por environment (dev/staging/prod)
- [ ] Backup e restore scripts
- [ ] Documentação OpenAPI completa com exemplos

### Release 4 (Produção)
- [ ] Multi-tenancy
- [ ] Webhooks para integrações (Slack, Teams)
- [ ] Fila de tarefas assíncronas (Celery + Redis)
- [ ] Event sourcing para auditoria
- [ ] Dashboard de métricas (Prometheus + Grafana)
- [ ] Testes de segurança (OWASP)

## 🤝 Contribuição

### Setup para Desenvolvedores

```bash
# 1. Clone e setup
git clone <repo>
cd projeto-tasks-api
python -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate no Windows

# 2. Instale dependências + dev tools
pip install -r requirements.txt
pip install black isort flake8 pytest-cov

# 3. Formato de código
black app/ tests/
isort app/ tests/

# 4. Lint
flake8 app/ tests/ --max-line-length=100

# 5. Testes
pytest tests/ --cov=app

# 6. Rodeia a API
uvicorn app.main:app --reload
```

### Convenções

- **Commits**: `feat: add endpoint`, `fix: bug in repository`, `test: add tests for`
- **Branches**: `feature/auth`, `bugfix/priority-calc`, `docs/readme`
- **PEP8**: Máx 100 caracteres, usar Black + isort
- **Testes**: Cobertura mínima 60% nas rotas

### Reportar Issues

1. Abrir issue em GitHub com template: Bug/Feature/Question
2. Descrever comportamento esperado vs. observado
3. Incluir logs e steps para reproduzir

## 📄 Licença

Distribuído sob licença **MIT**. Veja [LICENSE](LICENSE) para detalhes.

---

## 🔗 Referências & Recursos

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Pydantic**: https://docs.pydantic.dev/latest/
- **Pytest**: https://docs.pytest.org/
- **SQLite**: https://www.sqlite.org/docs.html
- **HTTP Status Codes**: https://httpwg.org/specs/rfc7231.html#status.codes

## 📞 Suporte

- **Issues**: GitHub Issues
- **Documentação Técnica**: [docs/](docs/)
- **Swagger UI**: http://localhost:8000/docs (quando executando)

---

**Última atualização**: Maio de 2026  
**Status**: MVP (Produto Mínimo Viável)  
**Mantido por**: Equipe de Desenvolvimento

### 5. Rodar a aplicação

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 6. Acessar a documentação

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## Roadmap de Releases

### v0.1.0 (MVP) - Abril 2026
- [x] Configuração inicial do projeto
- [x] Estrutura base com FastAPI
- [ ] CRUD de tarefas (Create, Read, Update, Delete)
- [ ] Modelos Pydantic para validação
- [ ] Testes unitários básicos

### v0.2.0 - Maio 2026
- [ ] Priorização básica manual (LOW, MEDIUM, HIGH, CRITICAL)
- [ ] Filtros por status e prioridade
- [ ] Ordenação de tarefas
- [ ] Validação de datas

### v0.3.0 - Junho 2026
- [ ] Integração com IA para sugestão de prioridades
- [ ] Análise automática de contexto de tarefas
- [ ] Recomendações de re-priorização
- [ ] Testes de integração

### v1.0.0 - Julho 2026
- [ ] Migração para PostgreSQL
- [ ] Autenticação e autorização
- [ ] Rate limiting
- [ ] Deploy em produção
- [ ] Documentação completa

## 📚 Documentação da API

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📁 Estrutura do Projeto

```
.
├── app/                 # Código principal da aplicação
│   ├── __init__.py     # Inicializador do pacote
│   └── main.py         # Arquivo principal da API
├── tests/              # Testes unitários
├── requirements.txt    # Dependências do projeto
├── .env.example        # Exemplo de variáveis de ambiente
└── README.md           # Este arquivo
```

## 🔗 Endpoints Disponíveis

- `GET /` - Mensagem de boas-vindas
- `GET /api/health` - Verificação de saúde da API
- `GET /api/users/{user_id}` - Obtém informações de um usuário
- `POST /api/users` - Cria um novo usuário

## 📝 Próximos Passos

1. Configure seu `.env` baseado em `.env.example`
2. Implemente suas rotas e modelos
3. Adicione testes em `tests/`
4. Configure um banco de dados se necessário
5. Deploy em produção

## 🛠️ Tecnologias Utilizadas

- **FastAPI** - Framework web moderno e rápido
- **Uvicorn** - Servidor ASGI de alta performance
- **Pydantic** - Validação de dados

## 📞 Suporte

Para dúvidas ou problemas, consulte a documentação oficial:
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
