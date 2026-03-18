from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all models."""
    pass


from app.models.category import Category
from app.models.product import Product
from app.models.listing import Listing
from app.models.price_record import PriceSnapshot

__all__ = [
    "Base",
    "Category",
    "Product",
    "Listing",
    "PriceSnapshot",
]
