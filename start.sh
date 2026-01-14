#!/bin/bash
# Script para iniciar o servidor Villa Paraíso Backend

# Ativar ambiente virtual
source venv/Scripts/activate

# Verificar se PostgreSQL está rodando
echo "🔍 Verificando PostgreSQL..."
python -c "
import psycopg2
from app.config import settings
from urllib.parse import urlparse

try:
    parsed = urlparse(settings.database_url)
    conn = psycopg2.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        user=parsed.username,
        password=parsed.password,
        database='postgres',
        connect_timeout=2
    )
    conn.close()
    print('✅ PostgreSQL está acessível')
except Exception as e:
    print('⚠️  PostgreSQL não está acessível')
    print('   💡 Se estiver usando Docker, execute: docker compose up -d')
    print('   💡 Ou execute: python scripts/docker_setup.py')
    print('   O servidor iniciará, mas funcionalidades que requerem banco podem não funcionar')
    print('')
"

# Iniciar servidor
echo ""
echo "🚀 Iniciando servidor Villa Paraíso Backend..."
echo "📚 Documentação: http://localhost:8000/docs"
echo "🔗 API: http://localhost:8000"
echo ""
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
