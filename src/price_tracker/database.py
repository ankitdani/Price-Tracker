from datetime import datetime, timezone
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from sqlalchemy import Column, String, ForeignKey, Float, DateTime, create_engine

Base = declarative_base()

MAX_PRODUCTS = 10

class Product(Base):
    __tablename__ = "products"

    url = Column(String , primary_key=True)
    created_at = Column(
        DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    prices = relationship(
        "PriceHistory", back_populates="product", cascade="all, delete-orphan"
    )
    alerts = relationship("Alert", cascade="all, delete-orphan")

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

class Alert(Base):
    __tablename__ = "alerts"

    product_url = Column(String, ForeignKey("products.url"), primary_key=True)
    email = Column(String, primary_key=True)

class Database:
    def __init__(self, connection_string):
        self.engine = create_engine(connection_string)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def add_alert(self, url, email):
        session = self.Session()
        try:
            session.merge(Alert(product_url=url, email=email))
            session.commit()
        finally:
            session.close()

    def add_product(self, url):
        """Save the product, then delete the oldest products beyond MAX_PRODUCTS.

        Returns the URLs of the deleted products.
        """
        session = self.Session()
        try:
            session.merge(Product(url=url))
            session.flush()

            removed = []
            count = session.query(Product).count()
            if count > MAX_PRODUCTS:
                oldest = (
                    session.query(Product)
                    .filter(Product.url != url)
                    .order_by(Product.created_at.asc())
                    .limit(count - MAX_PRODUCTS)
                    .all()
                )
                for product in oldest:
                    removed.append(product.url)
                    session.delete(product)  # also deletes its prices and alerts

            session.commit()
            return removed
        finally:
            session.close()

    def remove_product(self, url):
        """Delete a product along with its price history and alerts."""
        session = self.Session()
        try:
            product = session.get(Product, url)
            if product is not None:
                session.delete(product)  # also deletes its prices and alerts
                session.commit()
        finally:
            session.close()

    def add_price(self, product_data):
        session = self.Session()
        try:
            price_history = PriceHistory(
                id=f"{product_data['url']}_{product_data['timestamp']}",
                product_url=product_data['url'],
                name=product_data['name'],
                price=product_data['price'],
                currency=product_data['currency'],
                image_url=product_data['image_url'],
                timestamp=product_data['timestamp']
            )
            session.add(price_history)
            session.commit()
        finally:
            session.close()

    def get_price_history(self,url):
        session = self.Session()
        try:
            return(
                session.query(PriceHistory)
                .filter(PriceHistory.product_url == url)
                .order_by(PriceHistory.timestamp.desc())
                .all()
            )
        finally:
            session.close()

    def get_all_products(self):
        session = self.Session()
        try:
            return session.query(Product).all()
        finally:
            session.close()
    def get_alert_emails(self, url):
        session = self.Session()
        try:
            rows = session.query(Alert.email).filter(Alert.product_url == url).all()
            return [row.email for row in rows]
        finally:
            session.close()