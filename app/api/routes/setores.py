"""
Endpoints de Setores
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from app.database import get_db
from app.models.setor import Setor
from app.models.lote import Lote, StatusLote
from app.schemas.setor import Setor as SetorSchema

router = APIRouter(prefix="/api/setores", tags=["Setores"])


@router.get("", response_model=List[SetorSchema])
async def get_setores(db: Session = Depends(get_db)):
    """
    Retorna lista de todos os setores com informações atualizadas
    """
    try:
        setores = db.query(Setor).order_by(Setor.nome).all()
        
        # Atualizar contadores dinamicamente
        for setor in setores:
            total = db.query(func.count(Lote.id)).filter(Lote.setor_id == setor.id).scalar()
            com_agua = db.query(func.count(Lote.id)).filter(
                Lote.setor_id == setor.id,
                Lote.tem_acesso_agua == True
            ).scalar()
            
            setor.total_lotes = total or 0
            setor.lotes_com_agua = com_agua or 0
        
        return setores
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar setores: {str(e)}")


@router.get("/slug/{slug}", response_model=SetorSchema)
async def get_setor_by_slug(slug: str, db: Session = Depends(get_db)):
    """
    Retorna um setor específico pelo slug
    """
    try:
        setor = db.query(Setor).filter(Setor.slug == slug).first()
        if not setor:
            raise HTTPException(status_code=404, detail="Setor não encontrado")
        
        # Atualizar contadores dinamicamente
        total = db.query(func.count(Lote.id)).filter(Lote.setor_id == setor.id).scalar()
        com_agua = db.query(func.count(Lote.id)).filter(
            Lote.setor_id == setor.id,
            Lote.tem_acesso_agua == True
        ).scalar()
        
        setor.total_lotes = total or 0
        setor.lotes_com_agua = com_agua or 0
        
        return setor
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar setor: {str(e)}")


@router.get("/{setor_id}", response_model=SetorSchema)
async def get_setor(setor_id: str, db: Session = Depends(get_db)):
    """
    Retorna um setor específico pelo ID
    """
    try:
        setor = db.query(Setor).filter(Setor.id == setor_id).first()
        if not setor:
            raise HTTPException(status_code=404, detail="Setor não encontrado")
        
        # Atualizar contadores dinamicamente
        total = db.query(func.count(Lote.id)).filter(Lote.setor_id == setor.id).scalar()
        com_agua = db.query(func.count(Lote.id)).filter(
            Lote.setor_id == setor.id,
            Lote.tem_acesso_agua == True
        ).scalar()
        
        setor.total_lotes = total or 0
        setor.lotes_com_agua = com_agua or 0
        
        return setor
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar setor: {str(e)}")
