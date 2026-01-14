"""
Script para inicializar banco de dados e criar extensão PostGIS
"""
import sys
from pathlib import Path
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import logging

# Adicionar raiz do projeto ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_db_params():
    """Extrai parâmetros da DATABASE_URL"""
    from urllib.parse import urlparse
    parsed = urlparse(settings.database_url)
    return {
        'user': parsed.username,
        'password': parsed.password,
        'host': parsed.hostname,
        'port': parsed.port or 5432,
        'database': parsed.path.lstrip('/') if parsed.path else 'postgres'
    }


def create_database():
    """Cria o banco de dados se não existir"""
    try:
        params = get_db_params()
        db_name = params['database']
        
        # Conectar ao banco postgres para criar novo banco
        conn_params = params.copy()
        conn_params['database'] = 'postgres'
        
        logger.info(f"🔌 Conectando ao PostgreSQL...")
        conn = psycopg2.connect(**conn_params)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()
        
        # Verificar se banco existe
        cur.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (db_name,)
        )
        exists = cur.fetchone()
        
        if not exists:
            logger.info(f"📦 Criando banco de dados '{db_name}'...")
            cur.execute(sql.SQL("CREATE DATABASE {}").format(
                sql.Identifier(db_name)
            ))
            logger.info(f"✅ Banco '{db_name}' criado com sucesso!")
        else:
            logger.info(f"ℹ️  Banco '{db_name}' já existe")
        
        cur.close()
        conn.close()
        
        # Conectar ao banco criado e criar extensão PostGIS
        logger.info(f"🗺️  Criando extensão PostGIS...")
        conn = psycopg2.connect(**params)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()
        
        cur.execute("CREATE EXTENSION IF NOT EXISTS postgis")
        logger.info("✅ Extensão PostGIS criada/verificada com sucesso!")
        
        cur.close()
        conn.close()
        
        return True
    except psycopg2.OperationalError as e:
        logger.error(f"❌ Erro ao conectar ao PostgreSQL: {e}")
        logger.error("\n💡 Verifique se:")
        logger.error("   1. PostgreSQL está instalado e rodando")
        logger.error("   2. As credenciais no .env estão corretas")
        logger.error("   3. O usuário tem permissão para criar bancos")
        return False
    except Exception as e:
        logger.error(f"❌ Erro inesperado: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    logger.info("🚀 Inicializando banco de dados...")
    success = create_database()
    sys.exit(0 if success else 1)
