# Arquitetura — Fluxo de Dados

Diagrama de componentes e fluxo de dados do MVP de Micro-API de Tarefas.

```mermaid
graph LR
    Client["📱 Client"]
    API["🔌 API Layer<br/>FastAPI Routes"]
    Service["⚙️ Service Layer<br/>Business Logic"]
    Repository["💾 Repository Layer<br/>Data Access"]
    DB["🗄️ SQLite"]
    PriorityAdvisor["🤖 Priority Advisor<br/>IA Integration"]
    AIService["☁️ External IA<br/>Service"]
    
    Client -->|HTTP Request| API
    API -->|validate & call| Service
    Service -->|CRUD ops| Repository
    Repository -->|read/write| DB
    Service -->|suggest priority| PriorityAdvisor
    PriorityAdvisor -->|API call| AIService
    AIService -->|priority result| PriorityAdvisor
    PriorityAdvisor -->|suggestion| Service
    Service -->|JSON response| API
    API -->|HTTP Response| Client
    
    DB -.->|persist| Repository
    style API fill:#4A90E2
    style Service fill:#7B68EE
    style Repository fill:#50C878
    style PriorityAdvisor fill:#FF6B6B
    style DB fill:#FFD700
    style AIService fill:#FF8C42
```

## Componentes

| Componente | Responsabilidade |
|---|---|
| **API Layer** | Rotas FastAPI, validação de requests, serialização de responses |
| **Service Layer** | Lógica de negócio, orquestração entre repository e external services |
| **Repository Layer** | Acesso a dados (CRUD), abstração do banco de dados |
| **Priority Advisor** | Integração com serviço de IA, sugestão de prioridades (desacoplado) |
| **SQLite** | Persistência local de tarefas (MVP) |
| **External IA Service** | Serviço externo (OpenAI, Ollama, etc.) para análise de contexto e recomendação de prioridades |

## Fluxo Principal (Criar Tarefa)

1. Cliente envia `POST /api/tasks` com payload JSON.
2. API Layer valida payload e chama Service.
3. Service orquestra chamada ao Repository (persistência).
4. Repository escreve em SQLite e retorna tarefa criada.
5. Service retorna resposta ao API Layer.
6. API Layer serializa e retorna 201 Created.

## Fluxo de Sugestão de Prioridade

1. Cliente envia `POST /api/tasks/{id}/suggest-priority`.
2. API Layer busca tarefa e chama Service.
3. Service delega ao Priority Advisor.
4. Priority Advisor chama External IA Service (com timeout).
5. External IA retorna sugestão (ou erro, que não impacta CRUD).
6. Priority Advisor retorna sugestão ao Service.
7. Service retorna sugestão sem persistir; cliente decide atualizar se desejar.

---

Documento versionável. Atualizar ao adicionar novos componentes.
