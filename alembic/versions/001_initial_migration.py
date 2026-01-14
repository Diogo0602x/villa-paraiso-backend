"""Initial migration

Revision ID: 001
Revises: 
Create Date: 2025-01-27

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Criar tabela setores
    op.create_table(
        'setores',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('nome', sa.String(length=255), nullable=False),
        sa.Column('slug', sa.String(length=255), nullable=False),
        sa.Column('total_lotes', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('lotes_com_agua', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('observacoes', sa.Text(), nullable=True),
        sa.Column('caminho_pasta', sa.String(length=500), nullable=True),
        sa.Column('cor', sa.String(length=7), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('slug')
    )
    op.create_index(op.f('ix_setores_slug'), 'setores', ['slug'], unique=False)
    
    # Criar tabela lotes
    op.create_table(
        'lotes',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('numero', sa.String(length=10), nullable=False),
        sa.Column('setor_id', sa.String(), nullable=False),
        sa.Column('tem_acesso_agua', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('frente_br060', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('area', sa.Integer(), nullable=True),
        sa.Column('status', sa.Enum('disponivel', 'reservado', 'vendido', 'indisponivel', name='statuslote'), nullable=True, server_default='disponivel'),
        sa.Column('observacoes', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['setor_id'], ['setores.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_lotes_numero'), 'lotes', ['numero'], unique=False)
    op.create_index(op.f('ix_lotes_setor_id'), 'lotes', ['setor_id'], unique=False)
    op.create_index(op.f('ix_lotes_status'), 'lotes', ['status'], unique=False)
    
    # Criar tabela dividas_empresa
    op.create_table(
        'dividas_empresa',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('descricao', sa.String(length=500), nullable=False),
        sa.Column('credor', sa.String(length=255), nullable=False),
        sa.Column('valor_total', sa.Numeric(precision=15, scale=2), nullable=False),
        sa.Column('valor_pago', sa.Numeric(precision=15, scale=2), nullable=True, server_default='0'),
        sa.Column('data_pagamento', sa.Date(), nullable=True),
        sa.Column('status', sa.Enum('pendente', 'parcialmente_paga', 'paga', 'cancelada', name='statusdividaempresa'), nullable=True, server_default='pendente'),
        sa.Column('observacoes', sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('dividas_empresa')
    op.drop_index(op.f('ix_lotes_status'), table_name='lotes')
    op.drop_index(op.f('ix_lotes_setor_id'), table_name='lotes')
    op.drop_index(op.f('ix_lotes_numero'), table_name='lotes')
    op.drop_table('lotes')
    op.drop_index(op.f('ix_setores_slug'), table_name='setores')
    op.drop_table('setores')
    op.execute('DROP TYPE IF EXISTS statuslote')
    op.execute('DROP TYPE IF EXISTS statusdividaempresa')
