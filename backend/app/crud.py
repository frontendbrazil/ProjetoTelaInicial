from datetime import datetime
from sqlalchemy.orm import Session
from . import models, schemas, auth


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def create_user(db: Session, user: schemas.UserCreate, role: str = "user"):
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed_password, role=role)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not auth.verify_password(password, user.hashed_password):
        return None
    return user


def create_product(db: Session, product: schemas.ProductCreate):
    db_product = models.Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def list_products(db: Session):
    return db.query(models.Product).all()


def create_sale(db: Session, sale_data: schemas.SaleCreate, user_id: int):
    total = 0
    items = []
    for item in sale_data.items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        if not product or product.stock < item.quantity:
            raise ValueError("Produto não disponível em estoque")
        product.stock -= item.quantity
        line_total = float(product.price) * item.quantity
        total += line_total
        items.append(models.SaleItem(product_id=product.id, quantity=item.quantity, unit_price=product.price))
    sale = models.Sale(user_id=user_id, total=total, created_at=datetime.utcnow())
    sale.items = items
    db.add(sale)
    db.commit()
    db.refresh(sale)
    return sale


def list_sales(db: Session):
    return db.query(models.Sale).order_by(models.Sale.created_at.desc()).all()


def create_account(db: Session, account: schemas.AccountCreate):
    account_item = models.Account(**account.dict(), status="open")
    db.add(account_item)
    db.commit()
    db.refresh(account_item)
    return account_item


def list_accounts(db: Session):
    return db.query(models.Account).all()


def daily_revenue(db: Session):
    return db.query(models.Sale).all()
