"""
Schemas para Setor
"""
from pydantic import BaseModel
from typing import Optional


class SetorBase(BaseModel):
    """Schema base para Setor"""
    nome: str
    slug: str
    total_lotes: int = 0
    lotes_com_agua: int = 0
    cor: Optional[str] = None
    observacoes: Optional[str] = None
    caminho_pasta: Optional[str] = None


class Setor(SetorBase):
    """Schema de Setor"""
    id: str
    
    class Config:
        from_attributes = True


class SetorList(BaseModel):
    """Lista de setores"""
    setores: list[Setor]
