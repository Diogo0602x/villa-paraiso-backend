"""
Schemas para Lote
"""
from pydantic import BaseModel
from typing import Optional
from app.models.lote import StatusLote
from app.schemas.setor import Setor


class LoteBase(BaseModel):
    """Schema base para Lote"""
    numero: str
    setor_id: str
    status: StatusLote = StatusLote.DISPONIVEL
    tem_acesso_agua: bool = False
    frente_br060: bool = False
    area: Optional[int] = None
    observacoes: Optional[str] = None


class LoteCreate(LoteBase):
    """Schema para criar lote"""
    pass


class LoteUpdate(BaseModel):
    """Schema para atualizar lote"""
    numero: Optional[str] = None
    setor_id: Optional[str] = None
    status: Optional[StatusLote] = None
    tem_acesso_agua: Optional[bool] = None
    frente_br060: Optional[bool] = None
    area: Optional[int] = None
    observacoes: Optional[str] = None


class LoteVenda(BaseModel):
    """Schema para registrar venda de lote"""
    comprador: str
    valor_total: float
    forma_pagamento: str
    entrada: Optional[float] = None
    parcelamento: Optional[str] = None
    observacoes_venda: Optional[str] = None


class Lote(LoteBase):
    """Schema de Lote"""
    id: str
    # Campos de venda
    comprador: Optional[str] = None
    valor_total_venda: Optional[float] = None
    entrada_venda: Optional[float] = None
    parcelamento_venda: Optional[str] = None
    observacoes_venda: Optional[str] = None
    # Relacionamento
    setor: Optional[Setor] = None
    
    class Config:
        from_attributes = True


class LoteList(BaseModel):
    """Lista de lotes"""
    lotes: list[Lote]
