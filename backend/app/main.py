import os
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from . import models, schemas, crud
from .database import init_db, SessionLocal
from .deps import get_db, get_current_user, require_admin
from .auth import create_access_token

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        admin_user = crud.get_user_by_username(db, "admin")
        if not admin_user:
            crud.create_user(db, schemas.UserCreate(username="admin", password="admin123"), role="admin")
        yield
    finally:
        db.close()

app = FastAPI(title="ERP Dark SaaS API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

@app.post("/api/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuário ou senha inválidos")
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/users", response_model=schemas.UserOut)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    existing = crud.get_user_by_username(db, user.username)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuário já existe")
    return crud.create_user(db, user)

@app.get("/api/products", response_model=list[schemas.ProductOut])
def read_products(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.list_products(db)

@app.post("/api/products", response_model=schemas.ProductOut)
def add_product(product: schemas.ProductCreate, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    return crud.create_product(db, product)

@app.post("/api/sales", response_model=schemas.SaleOut)
def create_sale(sale: schemas.SaleCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    try:
        return crud.create_sale(db, sale, user_id=current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

@app.get("/api/sales", response_model=list[schemas.SaleOut])
def get_sales(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.list_sales(db)

@app.post("/api/accounts", response_model=schemas.AccountOut)
def add_account(account: schemas.AccountCreate, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    return crud.create_account(db, account)

@app.get("/api/accounts", response_model=list[schemas.AccountOut])
def get_accounts(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.list_accounts(db)

@app.get("/api/summary")
def summary(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    products = crud.list_products(db)
    sales = crud.list_sales(db)
    accounts = crud.list_accounts(db)
    total_stock = sum(product.stock for product in products)
    total_sales = sum(float(sale.total) for sale in sales)
    return {
        "products": len(products),
        "sales": len(sales),
        "total_stock": total_stock,
        "revenue": total_sales,
        "accounts": len(accounts),
    }
