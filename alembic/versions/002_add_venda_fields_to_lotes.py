"""add venda fields to lotes

Revision ID: 002
Revises: 48ba64c60f0a
Create Date: 2025-01-14 13:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '48ba64c60f0a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Alterar observacoes para Text para suportar textos maiores
    op.alter_column('lotes', 'observacoes',
                    existing_type=sa.String(length=1000),
                    type_=sa.Text(),
                    existing_nullable=True)
    
    # Adicionar campos de venda estruturados
    op.add_column('lotes', sa.Column('comprador', sa.String(length=255), nullable=True))
    op.add_column('lotes', sa.Column('valor_total_venda', sa.Numeric(precision=15, scale=2), nullable=True))
    op.add_column('lotes', sa.Column('entrada_venda', sa.Numeric(precision=15, scale=2), nullable=True))
    op.add_column('lotes', sa.Column('parcelamento_venda', sa.Text(), nullable=True))
    op.add_column('lotes', sa.Column('observacoes_venda', sa.Text(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    # Remover campos de venda
    op.drop_column('lotes', 'observacoes_venda')
    op.drop_column('lotes', 'parcelamento_venda')
    op.drop_column('lotes', 'entrada_venda')
    op.drop_column('lotes', 'valor_total_venda')
    op.drop_column('lotes', 'comprador')
    
    # Reverter observacoes para String
    op.alter_column('lotes', 'observacoes',
                    existing_type=sa.Text(),
                    type_=sa.String(length=1000),
                    existing_nullable=True)
