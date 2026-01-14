"""
Modelo DividaEmpresa
"""
from sqlalchemy import Column, String, Numeric, Date, Text, Enum as SQLEnum
from app.database import Base
import enum
from datetime import date


class StatusDividaEmpresa(str, enum.Enum):
    """Status da dívida"""
    PENDENTE = "pendente"
    PARCIALMENTE_PAGA = "parcialmente_paga"
    PAGA = "paga"
    CANCELADA = "cancelada"


class DividaEmpresa(Base):
    """Modelo de Dívida da Empresa"""
    
    __tablename__ = "dividas_empresa"
    
    id = Column(String, primary_key=True)
    descricao = Column(String(500), nullable=False)
    credor = Column(String(255), nullable=False)
    valor_total = Column(Numeric(15, 2), nullable=False)
    valor_pago = Column(Numeric(15, 2), default=0)
    data_pagamento = Column(Date, nullable=True)
    status = Column(SQLEnum(StatusDividaEmpresa, values_callable=lambda x: [e.value for e in x]), default=StatusDividaEmpresa.PENDENTE)
    observacoes = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<DividaEmpresa(id={self.id}, descricao={self.descricao}, valor_total={self.valor_total})>"
