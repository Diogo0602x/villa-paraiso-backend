"""remove coordenadas from lotes

Revision ID: 48ba64c60f0a
Revises: 001
Create Date: 2025-01-13 22:52:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '48ba64c60f0a'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Remover coluna coordenadas da tabela lotes
    op.drop_column('lotes', 'coordenadas')


def downgrade() -> None:
    """Downgrade schema."""
    # Recriar coluna coordenadas (usando geoalchemy2)
    from geoalchemy2 import Geometry
    op.add_column('lotes', sa.Column('coordenadas', Geometry('POLYGON', srid=4326, spatial_index=True), nullable=True))
