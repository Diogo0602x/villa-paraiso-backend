@echo off
REM Script para iniciar o servidor Villa Paraíso Backend (Windows)

REM Ativar ambiente virtual
call venv\Scripts\activate.bat

REM Verificar se PostgreSQL está rodando
echo 🔍 Verificando PostgreSQL...
python -c "import psycopg2; from app.config import settings; from urllib.parse import urlparse; parsed = urlparse(settings.database_url); conn = psycopg2.connect(host=parsed.hostname, port=parsed.port or 5432, user=parsed.username, password=parsed.password, database='postgres', connect_timeout=2); conn.close(); print('✅ PostgreSQL está acessível')" 2>nul || echo ⚠️  PostgreSQL não está acessível - O servidor iniciará, mas funcionalidades que requerem banco podem não funcionar

echo.
echo 🚀 Iniciando servidor Villa Paraíso Backend...
echo 📚 Documentação: http://localhost:8000/docs
echo 🔗 API: http://localhost:8000
echo.
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
