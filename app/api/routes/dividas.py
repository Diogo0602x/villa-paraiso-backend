"""
Endpoints de Dívidas da Empresa
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal
from app.database import get_db
from app.models.divida_empresa import DividaEmpresa, StatusDividaEmpresa
from app.schemas.divida_empresa import (
    DividaEmpresa as DividaEmpresaSchema,
    DividaEmpresaCreate,
    DividaEmpresaUpdate
)

router = APIRouter(prefix="/api/dividas", tags=["Dívidas"])


@router.get("", response_model=List[DividaEmpresaSchema])
async def get_dividas(
    status: Optional[StatusDividaEmpresa] = Query(None, description="Filtrar por status"),
    credor: Optional[str] = Query(None, description="Filtrar por credor"),
    db: Session = Depends(get_db),
):
    """
    Retorna lista de todas as dívidas da empresa
    """
    try:
        query = db.query(DividaEmpresa)
        
        if status:
            query = query.filter(DividaEmpresa.status == status)
        if credor:
            query = query.filter(DividaEmpresa.credor.ilike(f"%{credor}%"))
        
        dividas = query.order_by(DividaEmpresa.valor_total.desc()).all()
        return dividas
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar dívidas: {str(e)}")


@router.get("/resumo/total", response_model=dict)
async def get_resumo_dividas(db: Session = Depends(get_db)):
    """
    Retorna resumo financeiro das dívidas
    """
    try:
        dividas = db.query(DividaEmpresa).all()
        
        valor_total = sum(Decimal(str(d.valor_total)) for d in dividas)
        valor_pago = sum(Decimal(str(d.valor_pago)) for d in dividas)
        valor_a_pagar = valor_total - valor_pago
        
        dividas_pendentes = sum(1 for d in dividas if d.status == StatusDividaEmpresa.PENDENTE)
        dividas_parciais = sum(1 for d in dividas if d.status == StatusDividaEmpresa.PARCIALMENTE_PAGA)
        dividas_pagas = sum(1 for d in dividas if d.status == StatusDividaEmpresa.PAGA)
        
        return {
            "valor_total": float(valor_total),
            "valor_pago": float(valor_pago),
            "valor_a_pagar": float(valor_a_pagar),
            "total_dividas": len(dividas),
            "dividas_pendentes": dividas_pendentes,
            "dividas_parciais": dividas_parciais,
            "dividas_pagas": dividas_pagas,
            "percentual_pago": float((valor_pago / valor_total * 100) if valor_total > 0 else 0),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao calcular resumo: {str(e)}")


@router.get("/{divida_id}", response_model=DividaEmpresaSchema)
async def get_divida(divida_id: str, db: Session = Depends(get_db)):
    """
    Retorna uma dívida específica
    """
    try:
        divida = db.query(DividaEmpresa).filter(DividaEmpresa.id == divida_id).first()
        if not divida:
            raise HTTPException(status_code=404, detail="Dívida não encontrada")
        return divida
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar dívida: {str(e)}")


@router.post("", response_model=DividaEmpresaSchema, status_code=201)
async def create_divida(
    divida_data: DividaEmpresaCreate,
    db: Session = Depends(get_db)
):
    """
    Cria uma nova dívida
    """
    try:
        import uuid
        from datetime import date
        
        # Validar valores
        if divida_data.valor_total <= 0:
            raise HTTPException(status_code=400, detail="Valor total deve ser maior que zero")
        
        if divida_data.valor_pago < 0:
            raise HTTPException(status_code=400, detail="Valor pago não pode ser negativo")
        
        if divida_data.valor_pago > divida_data.valor_total:
            raise HTTPException(status_code=400, detail="Valor pago não pode ser maior que valor total")
        
        # Determinar status baseado nos valores
        if divida_data.valor_pago == 0:
            status = StatusDividaEmpresa.PENDENTE
        elif divida_data.valor_pago >= divida_data.valor_total:
            status = StatusDividaEmpresa.PAGA
            if not divida_data.data_pagamento:
                divida_data.data_pagamento = date.today()
        else:
            status = StatusDividaEmpresa.PARCIALMENTE_PAGA
        
        # Criar nova dívida
        nova_divida = DividaEmpresa(
            id=str(uuid.uuid4()),
            descricao=divida_data.descricao,
            credor=divida_data.credor,
            valor_total=divida_data.valor_total,
            valor_pago=divida_data.valor_pago,
            data_pagamento=divida_data.data_pagamento,
            status=status,
            observacoes=divida_data.observacoes
        )
        
        db.add(nova_divida)
        db.commit()
        db.refresh(nova_divida)
        
        return nova_divida
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao criar dívida: {str(e)}")


@router.put("/{divida_id}", response_model=DividaEmpresaSchema)
async def update_divida(
    divida_id: str,
    divida_data: DividaEmpresaUpdate,
    db: Session = Depends(get_db)
):
    """
    Atualiza uma dívida existente
    """
    try:
        from datetime import date
        
        divida = db.query(DividaEmpresa).filter(DividaEmpresa.id == divida_id).first()
        if not divida:
            raise HTTPException(status_code=404, detail="Dívida não encontrada")
        
        # Atualizar campos fornecidos
        if divida_data.descricao is not None:
            divida.descricao = divida_data.descricao
        
        if divida_data.credor is not None:
            divida.credor = divida_data.credor
        
        if divida_data.valor_total is not None:
            if divida_data.valor_total <= 0:
                raise HTTPException(status_code=400, detail="Valor total deve ser maior que zero")
            divida.valor_total = divida_data.valor_total
        
        if divida_data.valor_pago is not None:
            if divida_data.valor_pago < 0:
                raise HTTPException(status_code=400, detail="Valor pago não pode ser negativo")
            if divida_data.valor_pago > divida.valor_total:
                raise HTTPException(status_code=400, detail="Valor pago não pode ser maior que valor total")
            divida.valor_pago = divida_data.valor_pago
        
        if divida_data.data_pagamento is not None:
            divida.data_pagamento = divida_data.data_pagamento
        
        if divida_data.observacoes is not None:
            divida.observacoes = divida_data.observacoes
        
        # Atualizar status baseado nos valores
        if divida_data.status is not None:
            divida.status = divida_data.status
        else:
            # Determinar status automaticamente
            if divida.valor_pago == 0:
                divida.status = StatusDividaEmpresa.PENDENTE
            elif divida.valor_pago >= divida.valor_total:
                divida.status = StatusDividaEmpresa.PAGA
                if not divida.data_pagamento:
                    divida.data_pagamento = date.today()
            else:
                divida.status = StatusDividaEmpresa.PARCIALMENTE_PAGA
        
        db.commit()
        db.refresh(divida)
        
        return divida
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao atualizar dívida: {str(e)}")


@router.delete("/{divida_id}", status_code=204)
async def delete_divida(divida_id: str, db: Session = Depends(get_db)):
    """
    Deleta uma dívida
    """
    try:
        divida = db.query(DividaEmpresa).filter(DividaEmpresa.id == divida_id).first()
        if not divida:
            raise HTTPException(status_code=404, detail="Dívida não encontrada")
        
        db.delete(divida)
        db.commit()
        return None
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao deletar dívida: {str(e)}")


@router.get("/filtros/pagas", response_model=List[DividaEmpresaSchema])
async def get_dividas_pagas(
    credor: Optional[str] = Query(None, description="Filtrar por credor"),
    db: Session = Depends(get_db),
):
    """
    Retorna apenas dívidas pagas
    """
    try:
        query = db.query(DividaEmpresa).filter(
            DividaEmpresa.status == StatusDividaEmpresa.PAGA
        )
        
        if credor:
            query = query.filter(DividaEmpresa.credor.ilike(f"%{credor}%"))
        
        dividas = query.order_by(DividaEmpresa.valor_total.desc()).all()
        return dividas
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar dívidas pagas: {str(e)}")


@router.get("/filtros/nao-pagas", response_model=List[DividaEmpresaSchema])
async def get_dividas_nao_pagas(
    credor: Optional[str] = Query(None, description="Filtrar por credor"),
    db: Session = Depends(get_db),
):
    """
    Retorna apenas dívidas não pagas (pendentes e parcialmente pagas)
    """
    try:
        query = db.query(DividaEmpresa).filter(
            DividaEmpresa.status.in_([
                StatusDividaEmpresa.PENDENTE,
                StatusDividaEmpresa.PARCIALMENTE_PAGA
            ])
        )
        
        if credor:
            query = query.filter(DividaEmpresa.credor.ilike(f"%{credor}%"))
        
        dividas = query.order_by(DividaEmpresa.valor_total.desc()).all()
        return dividas
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar dívidas não pagas: {str(e)}")


@router.get("/filtros/pendentes", response_model=List[DividaEmpresaSchema])
async def get_dividas_pendentes(
    credor: Optional[str] = Query(None, description="Filtrar por credor"),
    db: Session = Depends(get_db),
):
    """
    Retorna apenas dívidas pendentes (não pagas)
    """
    try:
        query = db.query(DividaEmpresa).filter(
            DividaEmpresa.status == StatusDividaEmpresa.PENDENTE
        )
        
        if credor:
            query = query.filter(DividaEmpresa.credor.ilike(f"%{credor}%"))
        
        dividas = query.order_by(DividaEmpresa.valor_total.desc()).all()
        return dividas
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar dívidas pendentes: {str(e)}")


@router.get("/filtros/por-valor", response_model=List[DividaEmpresaSchema])
async def get_dividas_por_valor(
    valor_minimo: Optional[float] = Query(None, description="Valor mínimo"),
    valor_maximo: Optional[float] = Query(None, description="Valor máximo"),
    credor: Optional[str] = Query(None, description="Filtrar por credor"),
    status: Optional[StatusDividaEmpresa] = Query(None, description="Filtrar por status"),
    db: Session = Depends(get_db),
):
    """
    Retorna dívidas filtradas por valor (mínimo e/ou máximo)
    """
    try:
        query = db.query(DividaEmpresa)
        
        if valor_minimo is not None:
            query = query.filter(DividaEmpresa.valor_total >= valor_minimo)
        
        if valor_maximo is not None:
            query = query.filter(DividaEmpresa.valor_total <= valor_maximo)
        
        if credor:
            query = query.filter(DividaEmpresa.credor.ilike(f"%{credor}%"))
        
        if status:
            query = query.filter(DividaEmpresa.status == status)
        
        dividas = query.order_by(DividaEmpresa.valor_total.desc()).all()
        return dividas
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar dívidas por valor: {str(e)}")
