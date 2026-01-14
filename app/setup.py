"""
Módulo de setup automático do banco de dados
Executa migrations e popula dados automaticamente no startup
"""
import logging
import os
from pathlib import Path
from alembic.config import Config
from alembic import command
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError
from app.database import SessionLocal, engine
from app.models.setor import Setor
from app.models.lote import Lote
from app.models.divida_empresa import DividaEmpresa

logger = logging.getLogger(__name__)


def run_migrations():
    """Aplicar migrations do Alembic automaticamente"""
    try:
        logger.info("🔄 Aplicando migrations do Alembic...")
        
        # Caminho para o arquivo alembic.ini
        alembic_ini_path = Path(__file__).parent.parent / "alembic.ini"
        
        # Criar configuração do Alembic
        alembic_cfg = Config(str(alembic_ini_path))
        
        # Aplicar migrations até a versão mais recente
        command.upgrade(alembic_cfg, "head")
        
        logger.info("✅ Migrations aplicadas com sucesso")
        return True
    except Exception as e:
        logger.warning(f"⚠️  Erro ao aplicar migrations: {e}")
        logger.info("   💡 Isso é normal se as migrations já foram aplicadas")
        return False


def needs_seed_data(db: Session) -> bool:
    """Verificar se o banco precisa ser populado com dados iniciais"""
    try:
        # Verificar se já existem setores
        setores_count = db.query(Setor).count()
        
        if setores_count > 0:
            logger.info(f"📊 Banco já possui {setores_count} setores - pulando seed")
            return False
        
        logger.info("📭 Banco vazio - será populado com dados iniciais")
        return True
    except Exception as e:
        logger.warning(f"⚠️  Erro ao verificar dados: {e}")
        # Em caso de erro, tenta popular (pode ser que a tabela não exista ainda)
        return True


def seed_initial_data(db: Session):
    """Popular banco com dados iniciais"""
    try:
        logger.info("🌱 Populando banco com dados iniciais...")
        
        # Garantir que o path do projeto está no sys.path
        import sys
        project_root = Path(__file__).parent.parent
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))
        
        # Importar funções de seed
        from scripts.seed import seed_setores, seed_lotes
        from scripts.seed_vendas import registrar_vendas
        from scripts.seed_dividas import seed_dividas
        
        # 1. Criar setores e lotes
        logger.info("   📍 Criando setores e lotes...")
        setores_map = seed_setores(db)
        seed_lotes(db, setores_map)
        
        # 2. Registrar vendas (se o script existir e não falhar)
        try:
            logger.info("   💰 Registrando vendas...")
            registrar_vendas(db)
        except Exception as e:
            logger.warning(f"   ⚠️  Vendas não foram registradas: {e}")
        
        # 3. Criar dívidas (se o script existir e não falhar)
        try:
            logger.info("   📋 Criando dívidas...")
            seed_dividas(db)
        except Exception as e:
            logger.warning(f"   ⚠️  Dívidas não foram criadas: {e}")
        
        db.commit()
        logger.info("✅ Dados iniciais populados com sucesso")
        return True
    except Exception as e:
        logger.error(f"❌ Erro ao popular dados: {e}", exc_info=True)
        db.rollback()
        return False


def setup_database():
    """
    Setup completo do banco de dados
    - Aplica migrations
    - Popula dados iniciais se necessário
    - Idempotente (pode rodar várias vezes)
    """
    logger.info("🚀 Iniciando setup automático do banco de dados...")
    
    try:
        # 1. Aplicar migrations
        run_migrations()
        
        # 2. Verificar e popular dados
        db = SessionLocal()
        try:
            if needs_seed_data(db):
                seed_initial_data(db)
            else:
                logger.info("✅ Banco já está populado")
        finally:
            db.close()
        
        logger.info("🎉 Setup automático concluído!")
        return True
        
    except OperationalError as e:
        logger.warning(f"⚠️  Banco de dados não está disponível: {e}")
        logger.info("   💡 A API continuará rodando, mas funcionalidades que requerem banco podem não funcionar")
        return False
    except Exception as e:
        logger.error(f"❌ Erro no setup automático: {e}", exc_info=True)
        logger.info("   💡 A API continuará rodando mesmo com erros no setup")
        return False
