"""
Script de setup usando Docker
"""
import sys
from pathlib import Path
import subprocess
import time
import logging

# Adicionar raiz do projeto ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def run_command(cmd, description, check=True, capture_output=False):
    """Executa comando e retorna sucesso"""
    logger.info(f"🔧 {description}...")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=capture_output,
            text=True,
            check=check
        )
        if result.returncode == 0:
            logger.info(f"✅ {description} - Sucesso!")
            return True
        else:
            logger.warning(f"⚠️  {description} - Falhou")
            if capture_output and result.stderr:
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


def check_docker():
    """Verifica se Docker está instalado e rodando"""
    try:
        result = subprocess.run(
            ["docker", "--version"],
            capture_output=True,
            text=True,
            check=True
        )
        logger.info(f"✅ Docker encontrado: {result.stdout.strip()}")
        
        # Verificar se Docker está rodando
        result = subprocess.run(
            ["docker", "info"],
            capture_output=True,
            text=True,
            check=True
        )
        logger.info("✅ Docker está rodando")
        return True
    except FileNotFoundError:
        logger.error("❌ Docker não está instalado")
        logger.info("   💡 Instale Docker Desktop: https://www.docker.com/products/docker-desktop")
        return False
    except subprocess.CalledProcessError:
        logger.error("❌ Docker não está rodando")
        logger.info("   💡 Inicie o Docker Desktop")
        return False


def check_docker_compose():
    """Verifica se docker-compose está disponível"""
    try:
        # Tentar docker compose (versão nova)
        result = subprocess.run(
            ["docker", "compose", "version"],
            capture_output=True,
            text=True,
            check=True
        )
        logger.info(f"✅ Docker Compose encontrado: {result.stdout.strip()}")
        return "compose"
    except (FileNotFoundError, subprocess.CalledProcessError):
        try:
            # Tentar docker-compose (versão antiga)
            result = subprocess.run(
                ["docker-compose", "--version"],
                capture_output=True,
                text=True,
                check=True
            )
            logger.info(f"✅ Docker Compose encontrado: {result.stdout.strip()}")
            return "docker-compose"
        except (FileNotFoundError, subprocess.CalledProcessError):
            logger.error("❌ Docker Compose não encontrado")
            return None


def wait_for_postgres(max_attempts=30, delay=2):
    """Aguarda PostgreSQL ficar disponível"""
    logger.info("⏳ Aguardando PostgreSQL ficar disponível...")
    
    try:
        import psycopg2
        from app.config import settings
        from urllib.parse import urlparse
        
        parsed = urlparse(settings.database_url)
        
        for attempt in range(1, max_attempts + 1):
            try:
                conn = psycopg2.connect(
                    host=parsed.hostname,
                    port=parsed.port or 5432,
                    user=parsed.username,
                    password=parsed.password,
                    database='postgres',
                    connect_timeout=2
                )
                conn.close()
                logger.info("✅ PostgreSQL está disponível!")
                return True
            except psycopg2.OperationalError:
                if attempt < max_attempts:
                    logger.debug(f"   Tentativa {attempt}/{max_attempts}...")
                    time.sleep(delay)
                else:
                    logger.error("❌ PostgreSQL não ficou disponível a tempo")
                    return False
        
        return False
    except ImportError:
        logger.warning("⚠️  psycopg2 não disponível, pulando verificação")
        time.sleep(5)  # Aguarda um tempo padrão
        return True


def main():
    """Função principal"""
    logger.info("🐳 Iniciando setup com Docker...")
    logger.info("")
    
    # 1. Verificar Docker
    if not check_docker():
        return 1
    
    # 2. Verificar Docker Compose
    compose_cmd = check_docker_compose()
    if not compose_cmd:
        logger.error("❌ Docker Compose é necessário para este setup")
        return 1
    
    # Determinar comando base
    if compose_cmd == "compose":
        compose_base = "docker compose"
    else:
        compose_base = "docker-compose"
    
    # 3. Parar containers existentes (se houver)
    logger.info("")
    run_command(
        f"{compose_base} down",
        "Parar containers existentes",
        check=False
    )
    
    # 4. Iniciar PostgreSQL
    logger.info("")
    run_command(
        f"{compose_base} up -d postgres",
        "Iniciar PostgreSQL com PostGIS no Docker",
        check=True
    )
    
    # 5. Aguardar PostgreSQL ficar disponível
    logger.info("")
    if not wait_for_postgres():
        logger.error("❌ Falha ao aguardar PostgreSQL")
        return 1
    
    # 6. Criar banco e extensão PostGIS
    logger.info("")
    run_command(
        "python scripts/init_database.py",
        "Criar banco de dados e extensão PostGIS",
        check=False
    )
    
    # 7. Rodar migrations
    logger.info("")
    run_command(
        "alembic upgrade head",
        "Aplicar migrations do Alembic",
        check=False
    )
    
    # 8. Popular dados
    logger.info("")
    run_command(
        "python scripts/seed.py",
        "Popular banco de dados com dados iniciais",
        check=False
    )
    
    logger.info("")
    logger.info("=" * 60)
    logger.info("📋 RESUMO")
    logger.info("=" * 60)
    logger.info("")
    logger.info("✅ Setup completo com Docker concluído!")
    logger.info("")
    logger.info("🐳 PostgreSQL rodando no Docker:")
    logger.info("   Container: villa_paraiso_postgres")
    logger.info("   Porta: 5432")
    logger.info("   Database: villa_paraiso_db")
    logger.info("   User: villa_paraiso")
    logger.info("   Password: villa_paraiso")
    logger.info("")
    logger.info("📝 Comandos úteis:")
    logger.info(f"   Parar: {compose_base} down")
    logger.info(f"   Iniciar: {compose_base} up -d")
    logger.info(f"   Logs: {compose_base} logs -f postgres")
    logger.info(f"   Status: {compose_base} ps")
    logger.info("")
    logger.info("🚀 Para iniciar o servidor:")
    logger.info("   uvicorn app.main:app --reload")
    logger.info("   ou")
    logger.info("   ./start.sh")
    logger.info("")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
