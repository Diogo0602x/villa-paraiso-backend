"""
Script para registrar vendas de lotes
"""
import sys
from pathlib import Path
from decimal import Decimal

# Adicionar raiz do projeto ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.lote import Lote, StatusLote
import uuid
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Dados das vendas
VENDAS = {
    # Chácara 136 - tem 3 registros financeiros (A, B, C) para a mesma chácara física
    136: {
        "136-A": {
            "comprador": "Guto",
            "valor_total": Decimal("180000.00"),
            "forma_pagamento": "Parcelado",
            "entrada": Decimal("50000.00"),
            "parcelamento": "6 parcelas de R$ 15.000,00 + 4 parcelas de R$ 10.000,00",
        },
        "136-B": {
            "comprador": "Edilson Barros",
            "valor_total": Decimal("40000.00"),
            "forma_pagamento": "À vista",
            "entrada": Decimal("40000.00"),
            "valor_pago": Decimal("40000.00"),
        },
        "136-C": {
            "comprador": "Grandão Martins",
            "valor_total": Decimal("25000.00"),
            "forma_pagamento": "Parcelado",
            "entrada": Decimal("12500.00"),
            "parcelamento": "5 parcelas de R$ 2.500,00",
        },
    },
    # Chácara 62
    62: {
        "comprador": "Dan & Talita e Família",
        "valor_total": Decimal("373613.80"),
        "forma_pagamento": "Parcelado",
        "entrada": Decimal("30000.00"),
        "parcelamento": "168 parcelas de R$ 1.973,90 + 12 parcelas de R$ 1.000,00",
    },
    # Chácara 61
    61: {
        "comprador": "Vavá",
        "valor_total": Decimal("360000.00"),
        "forma_pagamento": "Parcelado",
        "entrada": Decimal("90000.00"),
        "entrada_detalhada": "R$ 50.000,00 de entrada inicial + R$ 40.000,00 de alta",
        "parcelamento": "30 parcelas de R$ 9.000,00",
    },
    # Chácara 38
    38: {
        "comprador": "Dona Elo",
        "valor_total": Decimal("336000.00"),
        "forma_pagamento": "Parcelado",
        "entrada": Decimal("10000.00"),
        "parcelamento": "R$ 10.000,00 à vista + 3 parcelas de R$ 5.000,00 + 8 parcelas de R$ 2.200,00",
    },
    # Chácara 39
    39: {
        "comprador": "José Dalmo",
        "valor_total": Decimal("325000.00"),
        "forma_pagamento": "À vista",
        "entrada": Decimal("325000.00"),
        "valor_pago": Decimal("325000.00"),
    },
}


def formatar_venda_136(vendas_136: dict) -> str:
    """Formata informações das vendas da chácara 136"""
    obs_parts = [
        "CHÁCARA 136 - ÚNICA CHÁCARA FÍSICA (3 registros financeiros):",
        "",
    ]
    
    for sufixo, dados in vendas_136.items():
        obs_parts.append(f"{sufixo}:")
        obs_parts.append(f"  Comprador: {dados['comprador']}")
        obs_parts.append(f"  Valor Total: R$ {dados['valor_total']:,.2f}")
        obs_parts.append(f"  Forma de Pagamento: {dados['forma_pagamento']}")
        obs_parts.append(f"  Entrada: R$ {dados['entrada']:,.2f}")
        if "parcelamento" in dados:
            obs_parts.append(f"  Parcelamento: {dados['parcelamento']}")
        if "valor_pago" in dados:
            obs_parts.append(f"  Valor Pago: R$ {dados['valor_pago']:,.2f}")
        obs_parts.append("")
    
    return "\n".join(obs_parts)


def formatar_venda(numero: int, dados: dict) -> str:
    """Formata informações de venda para observações"""
    obs_parts = [
        f"VENDIDO - Chácara {numero}",
        f"Comprador: {dados['comprador']}",
        f"Valor Total: R$ {dados['valor_total']:,.2f}",
        f"Forma de Pagamento: {dados['forma_pagamento']}",
        f"Entrada: R$ {dados['entrada']:,.2f}",
    ]
    
    if "entrada_detalhada" in dados:
        obs_parts.append(f"Entrada Detalhada: {dados['entrada_detalhada']}")
    
    if "parcelamento" in dados:
        obs_parts.append(f"Parcelamento: {dados['parcelamento']}")
    
    if "valor_pago" in dados:
        obs_parts.append(f"Valor Pago: R$ {dados['valor_pago']:,.2f}")
    
    return "\n".join(obs_parts)


def registrar_vendas(db: Session):
    """Registra vendas dos lotes usando campos estruturados"""
    logger.info("💰 Registrando vendas de lotes...")
    
    total_atualizados = 0
    
    # Tratar chácara 136 separadamente (caso especial - múltiplas vendas)
    numero_136 = "136"
    lote_136 = db.query(Lote).filter(Lote.numero == numero_136).first()
    
    if lote_136:
        logger.info(f"📝 Registrando venda da chácara {numero_136} (caso especial - 3 registros financeiros)...")
        lote_136.status = StatusLote.VENDIDO
        
        # Para a chácara 136, usar a primeira venda (136-A) como principal
        # e manter todas as informações nas observações
        venda_principal = VENDAS[136]["136-A"]
        lote_136.comprador = venda_principal["comprador"]
        lote_136.valor_total_venda = venda_principal["valor_total"]
        lote_136.entrada_venda = venda_principal["entrada"]
        lote_136.parcelamento_venda = venda_principal.get("parcelamento")
        lote_136.observacoes_venda = "Chácara com 3 registros financeiros (136-A, 136-B, 136-C)"
        lote_136.observacoes = formatar_venda_136(VENDAS[136])
        
        db.add(lote_136)
        total_atualizados += 1
        logger.info(f"✓ Chácara {numero_136} atualizada (136-A, 136-B, 136-C)")
    else:
        logger.warning(f"⚠️  Chácara {numero_136} não encontrada no banco")
    
    # Tratar outras chácaras
    for numero, dados in VENDAS.items():
        if numero == 136:
            continue  # Já tratado acima
        
        numero_str = str(numero).zfill(3)
        lote = db.query(Lote).filter(Lote.numero == numero_str).first()
        
        if lote:
            logger.info(f"📝 Registrando venda da chácara {numero_str} (Comprador: {dados['comprador']})...")
            lote.status = StatusLote.VENDIDO
            
            # Salvar em campos estruturados
            lote.comprador = dados["comprador"]
            lote.valor_total_venda = dados["valor_total"]
            lote.entrada_venda = dados["entrada"]
            lote.parcelamento_venda = dados.get("parcelamento")
            
            # Observações específicas da venda
            obs_venda_parts = []
            if "entrada_detalhada" in dados:
                obs_venda_parts.append(dados["entrada_detalhada"])
            if "valor_pago" in dados:
                obs_venda_parts.append(f"Valor Pago: R$ {dados['valor_pago']:,.2f}")
            
            lote.observacoes_venda = "\n".join(obs_venda_parts) if obs_venda_parts else None
            
            # Manter observações gerais formatadas
            lote.observacoes = formatar_venda(numero, dados)
            
            db.add(lote)
            total_atualizados += 1
            logger.info(f"✓ Chácara {numero_str} atualizada")
        else:
            logger.warning(f"⚠️  Chácara {numero_str} não encontrada no banco")
    
    db.commit()
    logger.info(f"✅ Total: {total_atualizados} chácaras atualizadas com vendas")
    
    # Calcular resumo financeiro
    valor_total_vendido = Decimal("0")
    valor_total_recebido = Decimal("0")
    
    for numero, dados in VENDAS.items():
        if numero == 136:
            # Chácara 136 tem múltiplas vendas
            for sufixo, venda_data in dados.items():
                valor_total_vendido += venda_data["valor_total"]
                valor_total_recebido += venda_data.get("valor_pago", venda_data.get("entrada", Decimal("0")))
        else:
            # Outras chácaras têm uma única venda
            valor_total_vendido += dados["valor_total"]
            valor_total_recebido += dados.get("valor_pago", dados.get("entrada", Decimal("0")))
    
    logger.info("")
    logger.info("=" * 60)
    logger.info("📊 RESUMO FINANCEIRO")
    logger.info("=" * 60)
    logger.info(f"Valor Total Vendido: R$ {valor_total_vendido:,.2f}")
    logger.info(f"Valor Total Recebido: R$ {valor_total_recebido:,.2f}")
    logger.info(f"Valor a Receber: R$ {valor_total_vendido - valor_total_recebido:,.2f}")


def main():
    """Função principal"""
    logger.info("🚀 Iniciando registro de vendas...")
    
    db = SessionLocal()
    try:
        registrar_vendas(db)
        logger.info("🎉 Registro de vendas concluído com sucesso!")
    except Exception as e:
        logger.error(f"❌ Erro ao registrar vendas: {e}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
