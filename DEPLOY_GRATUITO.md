# 🚀 Deploy Gratuito - Villa Paraíso Backend

Guia **simples e direto** para colocar o backend e banco de dados no ar de forma **100% gratuita**.

---

## 🎯 Resumo Ultra-Rápido

**Escolha:** Render (mais fácil)  
**Tempo:** 5 minutos  
**Custo:** R$ 0,00

**3 passos:**
1. Criar PostgreSQL no Render (Free)
2. Criar Web Service conectado ao GitHub
3. Configurar `DATABASE_URL` e fazer deploy

**Pronto!** Sua API estará em: `https://seu-projeto.onrender.com`

---

## ⚡ Quick Start Detalhado (5 minutos) - Render

### Passo a Passo Visual

**1. Criar Conta**
- Acesse: https://render.com
- Login com GitHub

**2. Criar Banco PostgreSQL**
```
Dashboard → "New +" → "PostgreSQL"
├─ Name: villa-paraiso-db
├─ Database: villa_paraiso_db  
├─ User: villa_paraiso
├─ Plan: FREE
└─ Create Database
```
📋 **Copie a "Internal Database URL"** (vai precisar depois)

**3. Criar Web Service (Backend)**
```
Dashboard → "New +" → "Web Service"
├─ Connect GitHub → Escolha seu repositório
├─ Name: villa-paraiso-backend
├─ Environment: Python 3
├─ Build Command: pip install -r requirements.txt
├─ Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
└─ Plan: FREE
```

**4. Configurar Variáveis de Ambiente**
```
No Web Service → Aba "Environment" → "Add Environment Variable"
├─ DATABASE_URL = <cole_a_url_do_postgres>
├─ CORS_ORIGINS = ["*"]
└─ DEBUG = False
```

**5. Deploy Automático**
- Render faz deploy sozinho
- Aguarde 2-3 minutos
- ✅ Sua API: `https://villa-paraiso-backend.onrender.com`

**6. Aplicar Migrations (Importante!)**

**Opção A - Terminal do Render:**
```
Web Service → Aba "Shell" → Abrir terminal
```
Execute:
```bash
alembic upgrade head
python scripts/seed.py
python scripts/seed_vendas.py
python scripts/seed_dividas.py
```

**Opção B - Localmente (mais fácil):**
1. Copie a `DATABASE_URL` do Render
2. No seu computador, configure:
   ```bash
   export DATABASE_URL=<url_do_render>
   # ou no Windows:
   set DATABASE_URL=<url_do_render>
   ```
3. Execute:
   ```bash
   alembic upgrade head
   python scripts/seed.py
   python scripts/seed_vendas.py
   python scripts/seed_dividas.py
   ```

**🎉 Pronto!** Sua API está no ar e funcionando!

**Teste:** Acesse `https://villa-paraiso-backend.onrender.com/docs`

---

## 📋 Opções Gratuitas Detalhadas

### 🥇 **Opção 1: Render (Mais Fácil)**

**O que você ganha:**
- ✅ PostgreSQL gratuito (90 dias, depois $7/mês ou renovar)
- ✅ Backend FastAPI gratuito (suspende após 15min inativo)
- ✅ HTTPS automático
- ✅ Deploy automático via Git

**Passo a passo:**

1. **Criar conta no Render**
   - Acesse: https://render.com
   - Faça login com GitHub

2. **Criar Banco PostgreSQL**
   - No dashboard, clique em "New +" → "PostgreSQL"
   - Nome: `villa-paraiso-db`
   - Database: `villa_paraiso_db`
   - User: `villa_paraiso`
   - Region: Escolha mais próxima (ex: São Paulo se disponível)
   - Plano: **Free**
   - Clique em "Create Database"
   - **Copie a "Internal Database URL"** (será usada depois)

3. **Criar Web Service (Backend)**
   - No dashboard, clique em "New +" → "Web Service"
   - Conecte seu repositório GitHub
   - Escolha o repositório `villa-paraiso-backend`
   - Configurações:
     - **Name:** `villa-paraiso-backend`
     - **Environment:** `Python 3`
     - **Build Command:** `pip install -r requirements.txt`
     - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
     - **Plan:** **Free**

4. **Configurar Variáveis de Ambiente**
   - Na página do Web Service, vá em "Environment"
   - Adicione:
     ```
     DATABASE_URL=<cole_a_internal_database_url_aqui>
     APP_NAME=Villa Paraíso Backend
     APP_VERSION=1.0.0
     DEBUG=False
     CORS_ORIGINS=["*"]
     ```
   - Clique em "Save Changes"

5. **Deploy**
   - Render vai fazer deploy automaticamente
   - Aguarde alguns minutos
   - Sua API estará em: `https://villa-paraiso-backend.onrender.com`

6. **Aplicar Migrations**
   - No terminal do Render (ou localmente com DATABASE_URL configurada):
     ```bash
     alembic upgrade head
     python scripts/seed.py
     python scripts/seed_vendas.py
     python scripts/seed_dividas.py
     ```

---

### 🥈 **Opção 2: Railway (Mais Moderno)**

**O que você ganha:**
- ✅ PostgreSQL gratuito ($5 crédito/mês)
- ✅ Backend FastAPI gratuito ($5 crédito/mês)
- ✅ Sem suspensão automática
- ✅ Deploy automático

**Passo a passo:**

1. **Criar conta**
   - Acesse: https://railway.app
   - Login com GitHub

2. **Criar Projeto**
   - Clique em "New Project"
   - Escolha "Deploy from GitHub repo"
   - Selecione seu repositório

3. **Adicionar PostgreSQL**
   - No projeto, clique em "+ New"
   - Escolha "Database" → "PostgreSQL"
   - Railway cria automaticamente
   - Clique no banco → "Variables" → copie `DATABASE_URL`

4. **Configurar Backend**
   - Railway detecta automaticamente que é Python
   - Vá em "Settings" → "Variables"
   - Adicione:
     ```
     DATABASE_URL=<url_do_postgres_railway>
     APP_NAME=Villa Paraíso Backend
     APP_VERSION=1.0.0
     DEBUG=False
     CORS_ORIGINS=["*"]
     ```

5. **Configurar Start Command**
   - Em "Settings" → "Deploy"
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

6. **Deploy e Migrations**
   - Railway faz deploy automático
   - Para migrations, use o terminal do Railway ou localmente:
     ```bash
     alembic upgrade head
     python scripts/seed.py
     ```

---

### 🥉 **Opção 3: Supabase (Melhor PostgreSQL)**

**O que você ganha:**
- ✅ PostgreSQL gratuito (500MB, ilimitado)
- ✅ Backend pode usar Railway/Render
- ✅ Dashboard visual do banco
- ✅ API REST automática

**Passo a passo:**

1. **Criar projeto Supabase**
   - Acesse: https://supabase.com
   - Crie conta e novo projeto
   - Escolha região mais próxima

2. **Obter Connection String**
   - No projeto, vá em "Settings" → "Database"
   - Copie a "Connection string" (URI)
   - Formato: `postgresql://postgres:[PASSWORD]@[HOST]:5432/postgres`

3. **Usar com Render/Railway**
   - Use a connection string do Supabase como `DATABASE_URL`
   - Configure no backend (Render ou Railway)
   - Resto igual às opções anteriores

---

## 🔧 Configuração Necessária

### Variáveis de Ambiente para Produção

Configure estas variáveis na plataforma escolhida:

```env
DATABASE_URL=postgresql://user:password@host:5432/database
APP_NAME=Villa Paraíso Backend
APP_VERSION=1.0.0
DEBUG=False
CORS_ORIGINS=["*"]
```

**Nota:** O arquivo `app/config.py` já está configurado para ler essas variáveis automaticamente.

---

## 📝 Checklist de Deploy

- [ ] Conta criada na plataforma escolhida
- [ ] Banco PostgreSQL criado
- [ ] Backend criado e conectado ao Git
- [ ] Variáveis de ambiente configuradas
- [ ] Deploy realizado com sucesso
- [ ] Migrations aplicadas (`alembic upgrade head`)
- [ ] Dados populados (`python scripts/seed.py`)
- [ ] API testada (acessar `/docs`)

---

## 🎯 Recomendação Final

**Para começar rápido:** Use **Render**
- Mais simples de configurar
- Interface intuitiva
- Documentação excelente

**Para produção:** Use **Railway + Supabase**
- Railway: Backend estável
- Supabase: PostgreSQL robusto com dashboard

---

## 🔗 Links Úteis

- **Render:** https://render.com
- **Railway:** https://railway.app
- **Supabase:** https://supabase.com
- **Neon (PostgreSQL):** https://neon.tech

---

## ⚠️ Limitações dos Planos Gratuitos

### Render
- Backend suspende após 15min inativo (acorda na próxima requisição)
- PostgreSQL gratuito por 90 dias (depois precisa pagar ou criar novo)

### Railway
- $5 crédito/mês (geralmente suficiente para projetos pequenos)
- Se exceder, precisa adicionar cartão (mas não cobra se não usar)

### Supabase
- 500MB de banco (suficiente para começar)
- 2GB de transferência/mês

---

## 🆘 Problemas Comuns

**Erro: "Database connection failed"**
- Verifique se `DATABASE_URL` está correta
- Use a URL interna (Internal Database URL) no Render
- No Railway, use a variável `DATABASE_URL` automática

**Erro: "Module not found"**
- Verifique se `requirements.txt` está completo
- Render/Railway instalam automaticamente

**Backend não inicia**
- Verifique o Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Veja os logs no dashboard da plataforma

---

## 📞 Próximos Passos

1. ✅ Escolha uma plataforma (recomendo **Render** para começar)
2. ✅ Siga o passo a passo acima
3. ✅ Teste a API em produção (`/docs`)
4. ✅ Configure CORS se necessário (já está configurado para `["*"]`)
5. ✅ Atualize o frontend com a nova URL da API

**Sua API estará disponível em:**
- Render: `https://seu-projeto.onrender.com`
- Railway: `https://seu-projeto.railway.app`
- Supabase: Use com Railway/Render para o backend

---

## 📌 Checklist Final

Antes de considerar o deploy completo:

- [ ] Backend está rodando (status "Live" no Render)
- [ ] Banco PostgreSQL está ativo
- [ ] Migrations aplicadas (`alembic upgrade head`)
- [ ] Dados populados (`python scripts/seed.py`)
- [ ] API respondendo em `/docs`
- [ ] Endpoints testados (GET /api/setores, GET /api/lotes)
- [ ] CORS configurado corretamente
- [ ] Frontend atualizado com URL de produção

**Tudo certo?** 🎉 Seu backend está no ar e pronto para uso!
