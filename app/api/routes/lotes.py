"""
Endpoints de Lotes
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
import uuid
from app.database import get_db
from app.models.lote import Lote, StatusLote
from app.models.setor import Setor
from app.schemas.lote import (
    Lote as LoteSchema,
    LoteCreate,
    LoteUpdate,
    LoteVenda
)

router = APIRouter(prefix="/api/lotes", tags=["Lotes"])


@router.get("", response_model=List[LoteSchema])
async def get_lotes(
    setor_id: Optional[str] = Query(None, description="Filtrar por ID do setor"),
    setor_slug: Optional[str] = Query(None, description="Filtrar por slug do setor"),
    numero: Optional[str] = Query(None, description="Buscar por número do lote"),
    status: Optional[StatusLote] = Query(None, description="Filtrar por status"),
    tem_acesso_agua: Optional[bool] = Query(None, description="Filtrar por acesso à água"),
    frente_br060: Optional[bool] = Query(None, description="Filtrar por frente BR-060"),
    db: Session = Depends(get_db),
):
    """
    Retorna lista de todos os lotes com filtros opcionais
    """
    try:
        query = db.query(Lote).options(joinedload(Lote.setor))
        
        if setor_id:
            query = query.filter(Lote.setor_id == setor_id)
        
        if setor_slug:
            setor = db.query(Setor).filter(Setor.slug == setor_slug).first()
            if setor:
                query = query.filter(Lote.setor_id == setor.id)
            else:
                # Retornar lista vazia se setor não existir
                return []
        
        if numero:
            # Busca por número exato ou parcial
            query = query.filter(Lote.numero.like(f"%{numero}%"))
        
        if status:
            query = query.filter(Lote.status == status)
        
        if tem_acesso_agua is not None:
            query = query.filter(Lote.tem_acesso_agua == tem_acesso_agua)
        
        if frente_br060 is not None:
            query = query.filter(Lote.frente_br060 == frente_br060)
        
        lotes = query.order_by(Lote.numero).all()
        return lotes
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar lotes: {str(e)}")


@router.get("/resumo/status", response_model=dict)
async def get_resumo_lotes_status(db: Session = Depends(get_db)):
    """
    Retorna resumo de lotes por status
    """
    try:
        from sqlalchemy import func
        
        total = db.query(func.count(Lote.id)).scalar()
        disponiveis = db.query(func.count(Lote.id)).filter(Lote.status == StatusLote.DISPONIVEL).scalar()
        reservados = db.query(func.count(Lote.id)).filter(Lote.status == StatusLote.RESERVADO).scalar()
        vendidos = db.query(func.count(Lote.id)).filter(Lote.status == StatusLote.VENDIDO).scalar()
        indisponiveis = db.query(func.count(Lote.id)).filter(Lote.status == StatusLote.INDISPONIVEL).scalar()
        
        return {
            "total": total or 0,
            "disponiveis": disponiveis or 0,
            "reservados": reservados or 0,
            "vendidos": vendidos or 0,
            "indisponiveis": indisponiveis or 0,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao calcular resumo: {str(e)}")


@router.get("/{lote_id}", response_model=LoteSchema)
async def get_lote(lote_id: str, db: Session = Depends(get_db)):
    """
    Retorna um lote específico pelo ID ou número
    Tenta buscar por ID primeiro, depois por número se não encontrar
    """
    try:
        # Primeiro tenta buscar por ID
        lote = db.query(Lote).options(joinedload(Lote.setor)).filter(
            Lote.id == lote_id
        ).first()
        
        # Se não encontrou, tenta buscar por número
        if not lote:
            numero_normalizado = lote_id.zfill(3)
            lote = db.query(Lote).options(joinedload(Lote.setor)).filter(
                Lote.numero == numero_normalizado
            ).first()
        
        if not lote:
            raise HTTPException(status_code=404, detail="Lote não encontrado")
        
        return lote
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar lote: {str(e)}")


@router.post("", response_model=LoteSchema, status_code=201)
async def create_lote(lote_data: LoteCreate, db: Session = Depends(get_db)):
    """
    Cria um novo lote
    """
    try:
        # Verificar se o setor existe
        setor = db.query(Setor).filter(Setor.id == lote_data.setor_id).first()
        if not setor:
            raise HTTPException(status_code=404, detail="Setor não encontrado")
        
        # Verificar se já existe lote com o mesmo número no setor
        numero_normalizado = lote_data.numero.zfill(3)
        lote_existente = db.query(Lote).filter(
            Lote.numero == numero_normalizado,
            Lote.setor_id == lote_data.setor_id
        ).first()
        if lote_existente:
            raise HTTPException(status_code=400, detail=f"Já existe um lote com número {numero_normalizado} neste setor")
        
        # Criar novo lote
        novo_lote = Lote(
            id=str(uuid.uuid4()),
            numero=numero_normalizado,
            setor_id=lote_data.setor_id,
            status=lote_data.status,
            tem_acesso_agua=lote_data.tem_acesso_agua,
            frente_br060=lote_data.frente_br060,
            area=lote_data.area,
            observacoes=lote_data.observacoes
        )
        
        db.add(novo_lote)
        db.commit()
        db.refresh(novo_lote)
        
        # Recarregar com setor usando joinedload
        lote_com_setor = db.query(Lote).options(joinedload(Lote.setor)).filter(Lote.id == novo_lote.id).first()
        
        return lote_com_setor
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao criar lote: {str(e)}")


@router.put("/{lote_id}", response_model=LoteSchema)
async def update_lote(
    lote_id: str,
    lote_data: LoteUpdate,
    db: Session = Depends(get_db)
):
    """
    Atualiza um lote existente
    """
    try:
        # Buscar lote
        lote = db.query(Lote).filter(Lote.id == lote_id).first()
        if not lote:
            raise HTTPException(status_code=404, detail="Lote não encontrado")
        
        # Atualizar campos fornecidos
        if lote_data.numero is not None:
            numero_normalizado = lote_data.numero.zfill(3)
            # Verificar se o novo número já existe no setor
            if numero_normalizado != lote.numero:
                lote_existente = db.query(Lote).filter(
                    Lote.numero == numero_normalizado,
                    Lote.setor_id == lote.setor_id,
                    Lote.id != lote_id
                ).first()
                if lote_existente:
                    raise HTTPException(status_code=400, detail=f"Já existe um lote com número {numero_normalizado} neste setor")
            lote.numero = numero_normalizado
        
        if lote_data.setor_id is not None:
            # Verificar se o novo setor existe
            setor = db.query(Setor).filter(Setor.id == lote_data.setor_id).first()
            if not setor:
                raise HTTPException(status_code=404, detail="Setor não encontrado")
            lote.setor_id = lote_data.setor_id
        
        if lote_data.status is not None:
            lote.status = lote_data.status
        
        if lote_data.tem_acesso_agua is not None:
            lote.tem_acesso_agua = lote_data.tem_acesso_agua
        
        if lote_data.frente_br060 is not None:
            lote.frente_br060 = lote_data.frente_br060
        
        if lote_data.area is not None:
            lote.area = lote_data.area
        
        if lote_data.observacoes is not None:
            lote.observacoes = lote_data.observacoes
        
        db.commit()
        
        # Recarregar com setor usando joinedload
        lote_com_setor = db.query(Lote).options(joinedload(Lote.setor)).filter(Lote.id == lote_id).first()
        
        return lote_com_setor
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao atualizar lote: {str(e)}")


@router.delete("/{lote_id}", status_code=204)
async def delete_lote(lote_id: str, db: Session = Depends(get_db)):
    """
    Deleta um lote
    """
    try:
        lote = db.query(Lote).filter(Lote.id == lote_id).first()
        if not lote:
            raise HTTPException(status_code=404, detail="Lote não encontrado")
        
        db.delete(lote)
        db.commit()
        return None
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao deletar lote: {str(e)}")


@router.post("/{lote_id}/venda", response_model=LoteSchema)
async def registrar_venda(
    lote_id: str,
    venda_data: LoteVenda,
    db: Session = Depends(get_db)
):
    """
    Registra uma venda de lote usando campos estruturados
    """
    try:
        from decimal import Decimal
        
        # Buscar lote com setor
        lote = db.query(Lote).options(joinedload(Lote.setor)).filter(Lote.id == lote_id).first()
        if not lote:
            # Tentar buscar por número
            numero_normalizado = lote_id.zfill(3)
            lote = db.query(Lote).options(joinedload(Lote.setor)).filter(Lote.numero == numero_normalizado).first()
        
        if not lote:
            raise HTTPException(status_code=404, detail="Lote não encontrado")
        
        if lote.status == StatusLote.VENDIDO:
            raise HTTPException(status_code=400, detail="Lote já está vendido")
        
        # Atualizar status para vendido
        lote.status = StatusLote.VENDIDO
        
        # Salvar informações de venda em campos estruturados
        lote.comprador = venda_data.comprador
        lote.valor_total_venda = Decimal(str(venda_data.valor_total))
        lote.entrada_venda = Decimal(str(venda_data.entrada)) if venda_data.entrada else None
        lote.parcelamento_venda = venda_data.parcelamento
        lote.observacoes_venda = venda_data.observacoes_venda
        
        # Adicionar informação de venda nas observações gerais (opcional, para histórico)
        obs_parts = [f"VENDIDO - Chácara {lote.numero}"]
        obs_parts.append(f"Comprador: {venda_data.comprador}")
        obs_parts.append(f"Valor Total: R$ {venda_data.valor_total:,.2f}")
        obs_parts.append(f"Forma de Pagamento: {venda_data.forma_pagamento}")
        
        if venda_data.entrada:
            obs_parts.append(f"Entrada: R$ {venda_data.entrada:,.2f}")
        
        if venda_data.parcelamento:
            obs_parts.append(f"Parcelamento: {venda_data.parcelamento}")
        
        if venda_data.observacoes_venda:
            obs_parts.append(f"Observações: {venda_data.observacoes_venda}")
        
        # Adicionar às observações existentes ou criar novas
        if lote.observacoes:
            lote.observacoes = f"{lote.observacoes}\n\n" + "\n".join(obs_parts)
        else:
            lote.observacoes = "\n".join(obs_parts)
        
        db.commit()
        db.refresh(lote)
        
        return lote
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao registrar venda: {str(e)}")


@router.get("/filtros/vendidos", response_model=List[LoteSchema])
async def get_lotes_vendidos(
    setor_id: Optional[str] = Query(None, description="Filtrar por ID do setor"),
    setor_slug: Optional[str] = Query(None, description="Filtrar por slug do setor"),
    db: Session = Depends(get_db),
):
    """
    Retorna apenas lotes vendidos com filtros opcionais
    """
    try:
        query = db.query(Lote).options(joinedload(Lote.setor)).filter(
            Lote.status == StatusLote.VENDIDO
        )
        
        if setor_id:
            query = query.filter(Lote.setor_id == setor_id)
        
        if setor_slug:
            setor = db.query(Setor).filter(Setor.slug == setor_slug).first()
            if setor:
                query = query.filter(Lote.setor_id == setor.id)
            else:
                return []
        
        lotes = query.order_by(Lote.numero).all()
        return lotes
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar lotes vendidos: {str(e)}")


@router.get("/filtros/disponiveis", response_model=List[LoteSchema])
async def get_lotes_disponiveis(
    setor_id: Optional[str] = Query(None, description="Filtrar por ID do setor"),
    setor_slug: Optional[str] = Query(None, description="Filtrar por slug do setor"),
    tem_acesso_agua: Optional[bool] = Query(None, description="Filtrar por acesso à água"),
    frente_br060: Optional[bool] = Query(None, description="Filtrar por frente BR-060"),
    db: Session = Depends(get_db),
):
    """
    Retorna apenas lotes disponíveis para venda com filtros opcionais
    """
    try:
        query = db.query(Lote).options(joinedload(Lote.setor)).filter(
            Lote.status == StatusLote.DISPONIVEL
        )
        
        if setor_id:
            query = query.filter(Lote.setor_id == setor_id)
        
        if setor_slug:
            setor = db.query(Setor).filter(Setor.slug == setor_slug).first()
            if setor:
                query = query.filter(Lote.setor_id == setor.id)
            else:
                return []
        
        if tem_acesso_agua is not None:
            query = query.filter(Lote.tem_acesso_agua == tem_acesso_agua)
        
        if frente_br060 is not None:
            query = query.filter(Lote.frente_br060 == frente_br060)
        
        lotes = query.order_by(Lote.numero).all()
        return lotes
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar lotes disponíveis: {str(e)}")
