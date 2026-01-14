# Villa Paraíso Backend

Backend FastAPI para gerenciamento de lotes.

## 🚀 Deploy Gratuito

**Quer colocar no ar de graça?** Veja o guia completo: **[DEPLOY_GRATUITO.md](DEPLOY_GRATUITO.md)**

**Quick Start (Render - 5 minutos):**
1. Acesse https://render.com
2. Crie PostgreSQL (Free)
3. Crie Web Service conectado ao GitHub
4. Configure `DATABASE_URL` nas variáveis
5. Deploy automático! 🎉

---

## Pré-requisitos

- Python 3.11+
- Docker Desktop (para banco de dados)
- Git

## Configuração Inicial

1. **Clone o repositório**
   ```bash
   git clone <repo-url>
   cd villa_paraiso_backend
   ```

2. **Crie ambiente virtual**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Instale dependências**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure variáveis de ambiente**
   ```bash
   cp .env.example .env
   ```
   
   Edite o `.env` se necessário (por padrão usa as credenciais do Docker).

## Docker e Banco de Dados

### Subir Docker (PostgreSQL)

```bash
docker compose up -d
```

### Seed (Popular banco de dados)

```bash
python scripts/seed.py
```

### Aplicar Migrations (se necessário)

```bash
alembic upgrade head
```

## Rodar Projeto

```bash
uvicorn app.main:app --reload
```

A API estará disponível em: `http://localhost:8000`

- Documentação interativa: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Comandos Úteis

### Docker

```bash
# Parar PostgreSQL
docker compose down

# Ver logs
docker compose logs -f postgres

# Reiniciar (limpa dados)
docker compose down -v
docker compose up -d
```

### Banco de Dados

```bash
# Conectar ao banco
docker compose exec postgres psql -U villa_paraiso -d villa_paraiso_db

# Aplicar migrations
alembic upgrade head

# Reverter última migration
alembic downgrade -1
```

## Estrutura do Projeto

```
app/
  ├── api/routes/      # Endpoints da API
  ├── models/          # Modelos SQLAlchemy
  ├── schemas/         # Schemas Pydantic
  └── main.py          # Aplicação FastAPI

scripts/
  ├── seed.py          # Popular banco de dados
  └── docker_setup.py  # Setup automático Docker

alembic/               # Migrations do banco
```

## Endpoints Principais

- `GET /api/setores` - Listar setores
- `GET /api/setores/{id}` - Obter setor específico
- `GET /api/lotes` - Listar lotes
- `GET /api/lotes/{id}` - Obter lote específico

## Credenciais Padrão

- **Usuário:** villa_paraiso
- **Senha:** villa_paraiso
- **Banco:** villa_paraiso_db
- **Porta:** 5432
