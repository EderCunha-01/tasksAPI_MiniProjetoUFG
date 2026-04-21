# Instruções do Projeto FastAPI

## 📋 Objetivo

Projeto backend construído com FastAPI e Python 3.11.

## 🎯 Convenções do Projeto

- Linguagem: Python 3.11
- Framework: FastAPI
- Servidor: Uvicorn
- Gerenciador de pacotes: pip

## 📁 Estrutura de Pastas

- `app/` - Código principal da aplicação
- `tests/` - Testes unitários
- `requirements.txt` - Dependências

## 🚀 Como Iniciar

1. Criar ambiente virtual: `python -m venv venv`
2. Ativar: `venv\Scripts\activate` (Windows) ou `source venv/bin/activate` (Linux/Mac)
3. Instalar dependências: `pip install -r requirements.txt`
4. Executar: `uvicorn app.main:app --reload`

## 📚 Documentação

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 💡 Dicas

- Use o Swagger UI para testar endpoints
- Adicione novos endpoints em `app/main.py` ou em arquivos separados
- Implemente modelos Pydantic para validação de dados
- Configure CORS conforme necessário
