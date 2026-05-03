.PHONY: help install run test clean lint format coverage

# Variables
PYTHON := python
PIP := pip
PYTEST := pytest
VENV := venv
UVICORN := uvicorn
BLACK := black
ISORT := isort
FLAKE8 := flake8

# Colors for terminal output
BLUE := \033[0;34m
GREEN := \033[0;32m
RED := \033[0;31m
NC := \033[0m # No Color

help:
	@echo "$(BLUE)==== Micro-API de Tarefas - Makefile ====$(NC)"
	@echo ""
	@echo "$(GREEN)Targets disponíveis:$(NC)"
	@echo "  $(BLUE)make install$(NC)      - Instala dependências do projeto"
	@echo "  $(BLUE)make run$(NC)          - Executa a API em modo desenvolvimento"
	@echo "  $(BLUE)make test$(NC)         - Executa testes unitários"
	@echo "  $(BLUE)make coverage$(NC)     - Executa testes com cobertura"
	@echo "  $(BLUE)make lint$(NC)         - Verifica qualidade do código (flake8)"
	@echo "  $(BLUE)make format$(NC)       - Formata código (black + isort)"
	@echo "  $(BLUE)make clean$(NC)        - Remove arquivos temporários"
	@echo "  $(BLUE)make venv$(NC)         - Cria ambiente virtual"
	@echo ""

# Create virtual environment
venv:
	@echo "$(GREEN)Criando ambiente virtual...$(NC)"
	$(PYTHON) -m venv $(VENV)
	@echo "$(GREEN)✓ Ambiente virtual criado$(NC)"
	@echo "Ative com: source venv/bin/activate (Linux/macOS) ou venv\Scripts\activate (Windows)"

# Install dependencies
install:
	@echo "$(GREEN)Instalando dependências...$(NC)"
	$(PIP) install -r requirements.txt
	@echo "$(GREEN)✓ Dependências instaladas com sucesso$(NC)"

# Install dev dependencies
install-dev: install
	@echo "$(GREEN)Instalando ferramentas de desenvolvimento...$(NC)"
	$(PIP) install black isort flake8 pytest-cov
	@echo "$(GREEN)✓ Ferramentas de desenvolvimento instaladas$(NC)"

# Run API in development mode
run:
	@echo "$(GREEN)Iniciando API em modo desenvolvimento...$(NC)"
	@echo "$(BLUE)Acesse: http://localhost:8000$(NC)"
	@echo "$(BLUE)Documentação: http://localhost:8000/docs$(NC)"
	$(UVICORN) app.main:app --reload

# Run tests
test:
	@echo "$(GREEN)Executando testes...$(NC)"
	$(PYTEST) tests/ -v

# Run tests with coverage
coverage:
	@echo "$(GREEN)Executando testes com cobertura...$(NC)"
	$(PYTEST) tests/ --cov=app --cov-report=html --cov-report=term
	@echo "$(GREEN)✓ Relatório HTML gerado em: htmlcov/index.html$(NC)"

# Run specific test file
test-routes:
	@echo "$(GREEN)Executando testes de rotas...$(NC)"
	$(PYTEST) tests/test_task_routes.py -v

test-service:
	@echo "$(GREEN)Executando testes de serviço...$(NC)"
	$(PYTEST) tests/test_task_service.py -v

test-advisor:
	@echo "$(GREEN)Executando testes de priority advisor...$(NC)"
	$(PYTEST) tests/test_priority_advisor.py -v

# Code quality checks
lint:
	@echo "$(GREEN)Verificando qualidade do código...$(NC)"
	$(FLAKE8) app/ tests/ --max-line-length=100
	@echo "$(GREEN)✓ Verificação concluída$(NC)"

# Format code
format:
	@echo "$(GREEN)Formatando código...$(NC)"
	$(ISORT) app/ tests/
	$(BLACK) app/ tests/
	@echo "$(GREEN)✓ Código formatado$(NC)"

# Clean up temporary files
clean:
	@echo "$(GREEN)Limpando arquivos temporários...$(NC)"
	@find . -type f -name "*.pyc" -delete
	@find . -type d -name "__pycache__" -delete
	@find . -type d -name ".pytest_cache" -delete
	@find . -type d -name ".coverage" -delete
	@find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name ".env.local" -delete
	@echo "$(GREEN)✓ Limpeza concluída$(NC)"

# Clean + reinstall
reinstall: clean install
	@echo "$(GREEN)✓ Dependências reinstaladas$(NC)"

# Full setup for new developer
setup: venv install-dev
	@echo "$(GREEN)==== Setup Completo ====$(NC)"
	@echo "$(GREEN)✓ Ambiente pronto para desenvolvimento$(NC)"
	@echo ""
	@echo "$(BLUE)Próximos passos:$(NC)"
	@echo "  1. Ative o ambiente virtual"
	@echo "  2. Execute: make run"
	@echo "  3. Acesse: http://localhost:8000/docs"

# Database reset (if applicable)
db-reset:
	@echo "$(GREEN)Resetando banco de dados...$(NC)"
	@rm -f tasks.db
	@echo "$(GREEN)✓ Banco de dados resetado$(NC)"

# Check environment
check:
	@echo "$(GREEN)Verificando ambiente...$(NC)"
	@echo "Python: $$($(PYTHON) --version)"
	@echo "Pip: $$($(PIP) --version)"
	@which $(UVICORN) > /dev/null 2>&1 && echo "Uvicorn: $(GREEN)✓$(NC)" || echo "Uvicorn: $(RED)✗$(NC)"
	@which $(PYTEST) > /dev/null 2>&1 && echo "Pytest: $(GREEN)✓$(NC)" || echo "Pytest: $(RED)✗$(NC)"

# Run all checks
all: clean lint test
	@echo "$(GREEN)==== Todos os testes passaram! ====$(NC)"

# Default target
.DEFAULT_GOAL := help
