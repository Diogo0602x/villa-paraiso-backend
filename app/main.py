"""
Aplicação FastAPI principal
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.setup import setup_database
from app.api.routes import setores, lotes, dividas, resumo

# Criar aplicação
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(setores.router)
app.include_router(lotes.router)
app.include_router(dividas.router)
app.include_router(resumo.router)


@app.on_event("startup")
async def startup_event():
    """Inicializar banco de dados na startup"""
    import logging
    logger = logging.getLogger(__name__)
    
    # Configurar logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    try:
        # Setup automático: migrations + seed (se necessário)
        # Isso funciona mesmo sem shell no Render
        setup_database()
    except Exception as e:
        logger.warning(f"Não foi possível inicializar o banco na startup: {e}")
        logger.info("A API continuará rodando, mas funcionalidades que requerem banco podem não funcionar")


@app.get("/")
async def root():
    """Health check"""
    return {
        "message": f"{settings.app_name} v{settings.app_version}",
        "status": "ok",
    }


@app.get("/health")
async def health():
    """Health check detalhado"""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
    }
