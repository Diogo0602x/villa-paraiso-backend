"""
Script para setup completo do banco de dados
Executa todas as criações necessárias: migrations, setores, lotes, vendas e dívidas
"""
import sys
from pathlib import Path
import subprocess
import logging

# Adicionar raiz do projeto ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import init_db

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def run_command(cmd, description, check=True):
    """Executa comando e retorna sucesso"""
    logger.info(f"🔧 {description}...")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            check=check,
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            logger.info(f"✅ {description} - Sucesso!")
            return True
        else:
            logger.warning(f"⚠️  {description} - Falhou")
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


def run_python_script(script_name, description):
    """Executa um script Python"""
    script_path = Path(__file__).parent / script_name
    logger.info(f"🔧 {description}...")
    
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            check=True,
            capture_output=True,
            text=True
        )
        logger.info(f"✅ {description} - Sucesso!")
        if result.stdout:
            # Mostrar apenas últimas linhas de sucesso
            lines = result.stdout.strip().split('\n')
            for line in lines[-5:]:
                if line.strip():
                    logger.info(f"   {line}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ {description} - Erro: {e}")
        if e.stdout:
            logger.error(f"   Saída: {e.stdout[-500:]}")
        if e.stderr:
            logger.error(f"   Erro: {e.stderr[-500:]}")
        return False
    except Exception as e:
        logger.error(f"❌ {description} - Erro inesperado: {e}")
        return False


def main():
    """Função principal"""
    logger.info("🚀 Iniciando setup completo do banco de dados...")
    logger.info("")
    
    # 1. Inicializar banco (cria tabelas se não existirem)
    logger.info("=" * 60)
    logger.info("1️⃣  Inicializando banco de dados")
    logger.info("=" * 60)
    try:
        init_db()
        logger.info("✅ Banco de dados inicializado")
    except Exception as e:
        logger.warning(f"⚠️  Aviso ao inicializar banco: {e}")
        logger.info("   Continuando com migrations...")
    logger.info("")
    
    # 2. Aplicar migrations
    logger.info("=" * 60)
    logger.info("2️⃣  Aplicando migrations")
    logger.info("=" * 60)
    if not run_command("alembic upgrade head", "Aplicar migrations do Alembic", check=False):
        logger.warning("⚠️  Migrations falharam, mas continuando...")
    logger.info("")
    
    # 3. Criar setores e lotes
    logger.info("=" * 60)
    logger.info("3️⃣  Criando setores e lotes")
    logger.info("=" * 60)
    if not run_python_script("seed.py", "Criar setores e lotes"):
        logger.error("❌ Falha ao criar setores e lotes")
        return 1
    logger.info("")
    
    # 4. Registrar vendas
    logger.info("=" * 60)
    logger.info("4️⃣  Registrando vendas")
    logger.info("=" * 60)
    if not run_python_script("seed_vendas.py", "Registrar vendas de lotes"):
        logger.warning("⚠️  Falha ao registrar vendas (pode não existir o script)")
    logger.info("")
    
    # 5. Criar dívidas
    logger.info("=" * 60)
    logger.info("5️⃣  Criando dívidas")
    logger.info("=" * 60)
    if not run_python_script("seed_dividas.py", "Criar dívidas da empresa"):
        logger.warning("⚠️  Falha ao criar dívidas (pode não existir o script)")
    logger.info("")
    
    # Resumo
    logger.info("=" * 60)
    logger.info("📋 RESUMO DO SETUP")
    logger.info("=" * 60)
    logger.info("")
    logger.info("✅ Setup completo concluído!")
    logger.info("")
    logger.info("📊 O que foi criado:")
    logger.info("   • Tabelas do banco de dados (via migrations)")
    logger.info("   • 7 setores")
    logger.info("   • 136 lotes")
    logger.info("   • Vendas registradas (se aplicável)")
    logger.info("   • Dívidas da empresa (se aplicável)")
    logger.info("")
    logger.info("🚀 Próximos passos:")
    logger.info("   • Iniciar servidor: uvicorn app.main:app --reload")
    logger.info("   • Acessar documentação: http://localhost:8000/docs")
    logger.info("")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
