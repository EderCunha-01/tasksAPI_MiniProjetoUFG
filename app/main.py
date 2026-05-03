"""
FastAPI Backend Application
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.task_routes import router as task_router

# Initialize FastAPI application
app = FastAPI(
    title="Meu Backend API",
    description="API Backend com FastAPI",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especifique os domínios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(task_router)


# Exemplo de rota de saudação
@app.get("/")
async def root():
    """Rota raiz da API"""
    return {"message": "Bem-vindo à API FastAPI!"}


@app.get("/api/health")
async def health_check():
    """Verificação de saúde da API"""
    return {"status": "ok"}


@app.get("/api/users/{user_id}")
async def get_user(user_id: int):
    """
    Obtém informações de um usuário
    
    Args:
        user_id: ID do usuário
    
    Returns:
        Informações do usuário
    """
    return {
        "user_id": user_id,
        "name": f"Usuário {user_id}",
        "email": f"user{user_id}@example.com"
    }


@app.post("/api/users")
async def create_user(name: str, email: str):
    """
    Cria um novo usuário
    
    Args:
        name: Nome do usuário
        email: Email do usuário
    
    Returns:
        Dados do usuário criado
    """
    return {
        "user_id": 1,
        "name": name,
        "email": email,
        "created": True
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
