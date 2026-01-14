"""
Endpoints de Resumo e Estatísticas
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from decimal import Decimal
from app.database import get_db
from app.models.lote import Lote, StatusLote
from app.models.setor import Setor
from app.models.divida_empresa import DividaEmpresa, StatusDividaEmpresa

router = APIRouter(prefix="/api/resumo", tags=["Resumo"])


@router.get("/geral", response_model=dict)
async def get_resumo_geral(db: Session = Depends(get_db)):
    """
    Retorna resumo geral do sistema
    """
    try:
        # Lotes
        total_lotes = db.query(func.count(Lote.id)).scalar() or 0
        lotes_vendidos = db.query(func.count(Lote.id)).filter(Lote.status == StatusLote.VENDIDO).scalar() or 0
        lotes_disponiveis = db.query(func.count(Lote.id)).filter(Lote.status == StatusLote.DISPONIVEL).scalar() or 0
        
        # Setores
        total_setores = db.query(func.count(Setor.id)).scalar() or 0
        
        # Dívidas
        dividas = db.query(DividaEmpresa).all()
        valor_total_dividas = sum(Decimal(str(d.valor_total)) for d in dividas)
        valor_pago_dividas = sum(Decimal(str(d.valor_pago)) for d in dividas)
        valor_a_pagar_dividas = valor_total_dividas - valor_pago_dividas
        
        # Lotes com água
        lotes_com_agua = db.query(func.count(Lote.id)).filter(Lote.tem_acesso_agua == True).scalar() or 0
        
        return {
            "lotes": {
                "total": total_lotes,
                "disponiveis": lotes_disponiveis,
                "vendidos": lotes_vendidos,
                "com_agua": lotes_com_agua,
                "percentual_vendido": float((lotes_vendidos / total_lotes * 100) if total_lotes > 0 else 0),
            },
            "setores": {
                "total": total_setores,
            },
            "dividas": {
                "valor_total": float(valor_total_dividas),
                "valor_pago": float(valor_pago_dividas),
                "valor_a_pagar": float(valor_a_pagar_dividas),
                "total_dividas": len(dividas),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao calcular resumo: {str(e)}")
