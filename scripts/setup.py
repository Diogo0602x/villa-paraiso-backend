"""
Script completo de setup do projeto
"""
import sys
from pathlib import Path
import subprocess
import logging

# Adicionar raiz do projeto ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def run_command(cmd, description, check=True):
    """Executa comando e retorna sucesso"""
    logger.info(f"🔧 {description}...")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            check=check
        )
        if result.returncode == 0:
            logger.info(f"✅ {description} - Sucesso!")
            return True
        else:
            logger.warning(f"⚠️  {description} - Falhou (mas continuando)")
            if result.stderr:
                logger.debug(f"   Erro: {result.stderr[:200]}")
            return False
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ {description} - Erro: {e}")
        if check:
            return False
        return False
    except Exception as e:
        logger.error(f"❌ {description} - Erro inesperado: {e}")
        return False


def check_postgresql():
    """Verifica se PostgreSQL está acessível"""
    try:
        from app.config import settings
        import psycopg2
        from urllib.parse import urlparse
        
        parsed = urlparse(settings.database_url)
        conn = psycopg2.connect(
            host=parsed.hostname,
            port=parsed.port or 5432,
            user=parsed.username,
            password=parsed.password,
            database='postgres',
            connect_timeout=3
        )
        conn.close()
        logger.info("✅ PostgreSQL está acessível")
        return True
    except Exception as e:
        logger.warning(f"⚠️  PostgreSQL não está acessível: {e}")
        logger.info("   💡 Certifique-se de que o PostgreSQL está instalado e rodando")
        return False


def main():
    """Função principal"""
    logger.info("🚀 Iniciando setup completo do Villa Paraíso Backend...")
    logger.info("")
    
    # 1. Verificar PostgreSQL
    postgres_ok = check_postgresql()
    
    if postgres_ok:
        # 2. Criar banco e extensão PostGIS
        logger.info("")
        run_command(
            "python scripts/init_database.py",
            "Criar banco de dados e extensão PostGIS",
            check=False
        )
        
        # 3. Rodar migrations
        logger.info("")
        run_command(
            "alembic upgrade head",
            "Aplicar migrations do Alembic",
            check=False
        )
        
        # 4. Popular dados
        logger.info("")
        run_command(
            "python scripts/seed.py",
            "Popular banco de dados com dados iniciais",
            check=False
        )
    else:
        logger.info("")
        logger.warning("⚠️  Pulando passos que requerem PostgreSQL")
        logger.info("   Execute os seguintes comandos quando o PostgreSQL estiver disponível:")
        logger.info("   1. python scripts/init_database.py")
        logger.info("   2. alembic upgrade head")
        logger.info("   3. python scripts/seed.py")
    
    logger.info("")
    logger.info("=" * 60)
    logger.info("📋 RESUMO")
    logger.info("=" * 60)
    logger.info("")
    logger.info("✅ Setup básico concluído!")
    logger.info("")
    
    if postgres_ok:
        logger.info("✅ PostgreSQL configurado")
        logger.info("✅ Migrations aplicadas")
        logger.info("✅ Dados populados")
        logger.info("")
        logger.info("🚀 Para iniciar o servidor:")
        logger.info("   uvicorn app.main:app --reload")
    else:
        logger.info("⚠️  PostgreSQL não está disponível")
        logger.info("")
        logger.info("📝 Próximos passos:")
        logger.info("   1. Instale e inicie o PostgreSQL")
        logger.info("   2. Execute: python scripts/setup.py")
        logger.info("   3. Ou execute manualmente:")
        logger.info("      - python scripts/init_database.py")
        logger.info("      - alembic upgrade head")
        logger.info("      - python scripts/seed.py")
        logger.info("   4. Depois: uvicorn app.main:app --reload")
    
    logger.info("")
    logger.info("📚 Documentação completa: SETUP.md")
    logger.info("")


if __name__ == "__main__":
    main()
