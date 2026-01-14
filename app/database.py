"""
Configuração do banco de dados
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# Criar engine
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=settings.debug,
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para modelos
Base = declarative_base()


def get_db():
    """Dependency para obter sessão do banco"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Inicializar banco de dados"""
    import logging
    from sqlalchemy.exc import OperationalError
    
    logger = logging.getLogger(__name__)
    
    try:
        # Criar todas as tabelas
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Banco de dados inicializado com sucesso")
    except OperationalError as e:
        logger.warning(f"⚠️  Banco de dados não está disponível: {e}")
        logger.info("   💡 Certifique-se de que o PostgreSQL está rodando")
        logger.info("   💡 Execute: python scripts/init_database.py")
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar banco de dados: {e}", exc_info=True)
