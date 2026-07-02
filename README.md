# Dark SaaS Landing Page - ERP Comercial

Projeto de página de landing page para um sistema ERP enxuto de gestão comercial (PDV), com:

- Produtos, vendas, itens de venda, estoque e contas a pagar/receber
- Baixa automática de estoque na venda
- Fechamento de caixa e relatório de faturamento por período
- API REST com FastAPI e autenticação por token
- Frontend em Flask com consumo da API
- Testes automáticos com Pytest

## Estrutura do projeto

- `backend/` - API FastAPI e lógica de persistência
- `frontend/` - Aplicação Flask com landing page dark
- `docker-compose.yml` - Orquestração básica com MySQL, backend e frontend
- `.gitignore` - Arquivos ignorados pelo Git

## Como rodar

1. Instalar dependências no `backend` e `frontend`:

```powershell
cd backend
pip install -r requirements.txt
cd ..\frontend
pip install -r requirements.txt
```

2. Ajustar a variável `DATABASE_URL` para o MySQL local ou usar o `docker-compose`.
3. Rodar o backend FastAPI:

```powershell
cd backend
uvicorn app.main:app --reload
```

4. Rodar o frontend Flask:

```powershell
cd frontend
python app.py
```

5. Acesse `http://127.0.0.1:5000` para ver a landing page SaaS.

> O frontend agora exibe uma página de apresentação do ERP comercial com dashboard de demonstração, sem tela de login.

## Testes

```powershell
cd backend
pytest
```
