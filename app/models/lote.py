"""
Modelo Lote
"""
from sqlalchemy import Column, String, Boolean, Integer, ForeignKey, Enum as SQLEnum, Numeric, Text
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class StatusLote(str, enum.Enum):
    """Status do lote"""
    DISPONIVEL = "disponivel"
    RESERVADO = "reservado"
    VENDIDO = "vendido"
    INDISPONIVEL = "indisponivel"


class Lote(Base):
    """Modelo de Lote"""
    
    __tablename__ = "lotes"
    
    id = Column(String, primary_key=True)
    numero = Column(String(10), nullable=False, index=True)
    setor_id = Column(String, ForeignKey("setores.id"), nullable=False, index=True)
    
    # Características
    tem_acesso_agua = Column(Boolean, default=False)
    frente_br060 = Column(Boolean, default=False)
    area = Column(Integer, nullable=True)  # Área em m²
    
    # Status
    status = Column(SQLEnum(StatusLote, values_callable=lambda x: [e.value for e in x]), default=StatusLote.DISPONIVEL, index=True)
    
    observacoes = Column(Text, nullable=True)
    
    # Campos de Venda (estruturados)
    comprador = Column(String(255), nullable=True)
    valor_total_venda = Column(Numeric(15, 2), nullable=True)
    entrada_venda = Column(Numeric(15, 2), nullable=True)
    parcelamento_venda = Column(Text, nullable=True)
    observacoes_venda = Column(Text, nullable=True)
    
    # Relacionamentos
    setor = relationship("Setor", back_populates="lotes")
    
    def __repr__(self):
        return f"<Lote(id={self.id}, numero={self.numero}, status={self.status})>"
