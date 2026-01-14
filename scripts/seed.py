"""
Script para popular banco de dados com setores e lotes
"""
import sys
from pathlib import Path

# Adicionar raiz do projeto ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.setor import Setor
from app.models.lote import Lote, StatusLote
import uuid
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Distribuição de lotes por setor
DISTRIBUICAO_LOTES = {
    'setor-portal-do-cerrado': [1, 2, 3, 4, 5, 6, 7, 8, 19],  # 9 lotes
    'setor-vale-do-pequi': [9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23, 24, 25, 26],  # 17 lotes
    'setor-riacho-dourado': list(range(27, 46)),  # 27-45 (19 lotes)
    'setor-montes-claros': list(range(46, 63)),  # 46-62 (17 lotes)
    'setor-ipe-roxo': list(range(63, 104)),  # 63-103 (41 lotes)
    'setor-aguas-do-cerrado': list(range(104, 121)),  # 104-120 (17 lotes)
    'setor-vista-do-sol': list(range(121, 137)),  # 121-136 (16 lotes)
}

# Cores dos setores
CORES_SETORES = {
    'setor-portal-do-cerrado': '#F2DACE',
    'setor-vale-do-pequi': '#FDE5C0',
    'setor-riacho-dourado': '#FFD7ED',
    'setor-montes-claros': '#CCFEE1',
    'setor-vista-do-sol': '#deff8c',
    'setor-aguas-do-cerrado': '#C3E9FF',
    'setor-ipe-roxo': '#f4d7f5',
}


def seed_setores(db: Session):
    """Criar setores (idempotente - limpa existentes primeiro)"""
    logger.info("🌱 Criando setores...")
    
    # Limpar dados existentes (lotes primeiro por causa de foreign key)
    from app.models.lote import Lote
    lotes_count = db.query(Lote).count()
    setores_count = db.query(Setor).count()
    
    if lotes_count > 0:
        logger.info(f"🗑️  Removendo {lotes_count} lotes existentes...")
        db.query(Lote).delete()
        db.commit()
    
    if setores_count > 0:
        logger.info(f"🗑️  Removendo {setores_count} setores existentes...")
        db.query(Setor).delete()
        db.commit()
    
    setores_data = [
        {
            'id': str(uuid.uuid4()),
            'nome': 'Setor Portal do Cerrado',
            'slug': 'setor-portal-do-cerrado',
            'total_lotes': 9,
            'lotes_com_agua': 5,
            'cor': CORES_SETORES['setor-portal-do-cerrado'],
        },
        {
            'id': str(uuid.uuid4()),
            'nome': 'Setor Vale do Pequi',
            'slug': 'setor-vale-do-pequi',
            'total_lotes': 17,
            'lotes_com_agua': 8,
            'cor': CORES_SETORES['setor-vale-do-pequi'],
        },
        {
            'id': str(uuid.uuid4()),
            'nome': 'Setor Riacho Dourado',
            'slug': 'setor-riacho-dourado',
            'total_lotes': 19,
            'lotes_com_agua': 11,
            'cor': CORES_SETORES['setor-riacho-dourado'],
        },
        {
            'id': str(uuid.uuid4()),
            'nome': 'Setor Montes Claros',
            'slug': 'setor-montes-claros',
            'total_lotes': 17,
            'lotes_com_agua': 12,
            'cor': CORES_SETORES['setor-montes-claros'],
        },
        {
            'id': str(uuid.uuid4()),
            'nome': 'Setor Ipê Roxo',
            'slug': 'setor-ipe-roxo',
            'total_lotes': 41,
            'lotes_com_agua': 20,
            'cor': CORES_SETORES['setor-ipe-roxo'],
        },
        {
            'id': str(uuid.uuid4()),
            'nome': 'Setor Águas do Cerrado',
            'slug': 'setor-aguas-do-cerrado',
            'total_lotes': 17,
            'lotes_com_agua': 9,
            'cor': CORES_SETORES['setor-aguas-do-cerrado'],
        },
        {
            'id': str(uuid.uuid4()),
            'nome': 'Setor Vista do Sol',
            'slug': 'setor-vista-do-sol',
            'total_lotes': 16,
            'lotes_com_agua': 5,
            'cor': CORES_SETORES['setor-vista-do-sol'],
        },
    ]
    
    setores_map = {}
    for data in setores_data:
        setor = Setor(**data)
        db.add(setor)
        setores_map[data['slug']] = setor
    
    db.commit()
    logger.info(f"✓ {len(setores_data)} setores criados")
    return setores_map


def seed_lotes(db: Session, setores_map: dict):
    """Criar lotes"""
    logger.info("🌱 Criando lotes...")
    
    # Lista de lotes com acesso à água
    LOTES_COM_AGUA = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 104, 105, 106, 107, 108, 109, 110, 111, 112, 121, 122, 123, 124, 125]
    
    total_criados = 0
    
    for setor_slug, numeros in DISTRIBUICAO_LOTES.items():
        setor = setores_map[setor_slug]
        
        # Deletar lotes existentes do setor
        db.query(Lote).filter(Lote.setor_id == setor.id).delete()
        
        for numero in numeros:
            lote_id = str(uuid.uuid4())
            numero_str = str(numero).zfill(3)
            
            lote = Lote(
                id=lote_id,
                numero=numero_str,
                setor_id=setor.id,
                status=StatusLote.DISPONIVEL,
                tem_acesso_agua=numero in LOTES_COM_AGUA,
                frente_br060=False,
            )
            
            db.add(lote)
            total_criados += 1
        
        db.commit()
        logger.info(f"✓ {len(numeros)} lotes criados para {setor.nome}")
    
    logger.info(f"✅ Total: {total_criados} lotes criados")


def main():
    """Função principal"""
    logger.info("🚀 Iniciando seed do banco de dados...")
    
    # Inicializar banco
    init_db()
    
    db = SessionLocal()
    try:
        # Criar setores (já limpa existentes)
        setores_map = seed_setores(db)
        
        # Criar lotes (já limpa existentes por setor)
        seed_lotes(db, setores_map)
        
        logger.info("🎉 Seed concluído com sucesso!")
    except Exception as e:
        logger.error(f"❌ Erro no seed: {e}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
