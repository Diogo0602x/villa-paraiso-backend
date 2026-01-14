"""
Modelo Setor
"""
from sqlalchemy import Column, String, Integer, Text
from sqlalchemy.orm import relationship
from app.database import Base


class Setor(Base):
    """Modelo de Setor"""
    
    __tablename__ = "setores"
    
    id = Column(String, primary_key=True)
    nome = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, nullable=False, index=True)
    total_lotes = Column(Integer, default=0)
    lotes_com_agua = Column(Integer, default=0)
    observacoes = Column(Text, nullable=True)
    caminho_pasta = Column(String(500), nullable=True)
    cor = Column(String(7), nullable=True)  # Cor hex do setor
    
    # Relacionamentos
    lotes = relationship("Lote", back_populates="setor", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Setor(id={self.id}, nome={self.nome}, slug={self.slug})>"
