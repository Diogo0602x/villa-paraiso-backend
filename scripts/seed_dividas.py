"""
Script para popular dívidas da empresa
"""
import sys
from pathlib import Path
from decimal import Decimal
from datetime import date

# Adicionar raiz do projeto ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.divida_empresa import DividaEmpresa, StatusDividaEmpresa
import uuid
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Dados das dívidas
DIVIDAS = [
    {
        "descricao": "Financiamento imobiliário - Bradesco",
        "credor": "Bradesco",
        "valor_total": Decimal("1523456.78"),
        "valor_pago": Decimal("0.00"),
        "status": StatusDividaEmpresa.PENDENTE,
        "observacoes": None,
    },
    {
        "descricao": "Empréstimo empresarial - Sicoob",
        "credor": "Sicoob",
        "valor_total": Decimal("1234567.89"),
        "valor_pago": Decimal("0.00"),
        "status": StatusDividaEmpresa.PENDENTE,
        "observacoes": None,
    },
    {
        "descricao": "Financiamento - Caixa Econômica Federal",
        "credor": "Caixa",
        "valor_total": Decimal("1789123.45"),
        "valor_pago": Decimal("0.00"),
        "status": StatusDividaEmpresa.PENDENTE,
        "observacoes": None,
    },
    {
        "descricao": "Empréstimo - Banco do Brasil",
        "credor": "Banco do Brasil",
        "valor_total": Decimal("856789.12"),
        "valor_pago": Decimal("0.00"),
        "status": StatusDividaEmpresa.PENDENTE,
        "observacoes": None,
    },
]


def seed_dividas(db: Session):
    """Cria dívidas da empresa"""
    logger.info("💰 Registrando dívidas da empresa...")
    
    # Limpar dívidas existentes
    dividas_count = db.query(DividaEmpresa).count()
    if dividas_count > 0:
        logger.info(f"🗑️  Removendo {dividas_count} dívidas existentes...")
        db.query(DividaEmpresa).delete()
        db.commit()
    
    total_criadas = 0
    valor_total_dividas = Decimal("0")
    
    for divida_data in DIVIDAS:
        divida_id = str(uuid.uuid4())
        divida = DividaEmpresa(
            id=divida_id,
            descricao=divida_data["descricao"],
            credor=divida_data["credor"],
            valor_total=divida_data["valor_total"],
            valor_pago=divida_data["valor_pago"],
            status=divida_data["status"],
            observacoes=divida_data["observacoes"],
        )
        
        db.add(divida)
        total_criadas += 1
        valor_total_dividas += divida_data["valor_total"]
        logger.info(f"✓ Dívida criada: {divida_data['credor']} - R$ {divida_data['valor_total']:,.2f}")
    
    db.commit()
    logger.info(f"✅ Total: {total_criadas} dívidas criadas")
    
    logger.info("")
    logger.info("=" * 60)
    logger.info("📊 RESUMO DAS DÍVIDAS")
    logger.info("=" * 60)
    logger.info(f"Valor Total das Dívidas: R$ {valor_total_dividas:,.2f}")
    logger.info(f"Valor Total Pago: R$ {Decimal('0.00'):,.2f}")
    logger.info(f"Valor Total a Pagar: R$ {valor_total_dividas:,.2f}")
    logger.info("")
    logger.info("💡 Para verificar quanto falta pagar com base nas vendas:")
    logger.info("   Valor Recebido das Vendas - Valor Total das Dívidas = Saldo")


def main():
    """Função principal"""
    logger.info("🚀 Iniciando registro de dívidas...")
    
    db = SessionLocal()
    try:
        seed_dividas(db)
        logger.info("🎉 Registro de dívidas concluído com sucesso!")
    except Exception as e:
        logger.error(f"❌ Erro ao registrar dívidas: {e}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
