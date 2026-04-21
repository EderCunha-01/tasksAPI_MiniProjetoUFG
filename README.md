# Task Manager API - MVP

Micro-API para gestão de tarefas com priorização assistida por IA.

## Objetivo

Fornecer uma solução leve e eficiente para gerenciamento de tarefas, utilizando inteligência artificial para sugerir prioridades automaticamente. O MVP permite criar, listar, atualizar e deletar tarefas, com suporte a priorização inteligente baseada em critérios de contexto.

## Stack

- **Backend:** FastAPI 0.104+
- **Runtime:** Python 3.11+
- **Servidor:** Uvicorn
- **Validação:** Pydantic v2
- **Banco de Dados:** SQLite (MVP) / PostgreSQL (roadmap)
- **IA:** OpenAI API / Ollama (roadmap)
- **Testes:** pytest

## Como Rodar Localmente

### 1. Clonar o repositório

```bash
git clone <repo-url>
cd projeto
```

### 2. Criar ambiente virtual

```bash
python -m venv venv
```

### 3. Ativar ambiente virtual

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Instalar dependências

```bash
pip install -r requirements.txt
```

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
