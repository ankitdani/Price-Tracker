from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Column, String, ForeignKey, Float, DateTime

Base = declarative_base()

class Product(Base):
    __tablename__ = "products"

    url = Column(String , primary_key=True)
    prices = relationship(
        "PriceHistory", back_populates="product", cascade="all, delete-orphan"
    )

class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(String, primary_key=True)
    product_url = Column(String, ForeignKey("products.url"))
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    currency = Column(String, nullable=False)
    image_url = Column(String)
    timestamp = Column(DateTime, nullable=False)
    product = relationship("Product", back_populates="prices")
