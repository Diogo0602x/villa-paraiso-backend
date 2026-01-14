"""
Schemas para DividaEmpresa
"""
from pydantic import BaseModel
from typing import Optional
from datetime import date
from decimal import Decimal
from app.models.divida_empresa import StatusDividaEmpresa


class DividaEmpresaBase(BaseModel):
    """Schema base para DividaEmpresa"""
    descricao: str
    credor: str
    valor_total: Decimal
    valor_pago: Decimal = Decimal("0.00")
    data_pagamento: Optional[date] = None
    status: StatusDividaEmpresa = StatusDividaEmpresa.PENDENTE
    observacoes: Optional[str] = None


class DividaEmpresaCreate(DividaEmpresaBase):
    """Schema para criar dívida"""
    pass


class DividaEmpresaUpdate(BaseModel):
    """Schema para atualizar dívida"""
    descricao: Optional[str] = None
    credor: Optional[str] = None
    valor_total: Optional[Decimal] = None
    valor_pago: Optional[Decimal] = None
    data_pagamento: Optional[date] = None
    status: Optional[StatusDividaEmpresa] = None
    observacoes: Optional[str] = None


class DividaEmpresa(DividaEmpresaBase):
    """Schema de DividaEmpresa"""
    id: str
    
    class Config:
        from_attributes = True


class DividaEmpresaList(BaseModel):
    """Lista de dívidas"""
    dividas: list[DividaEmpresa]
