from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from sqlalchemy import Column, String, ForeignKey, Float, DateTime, create_engine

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
        session = self.Session()
        try:
            product = Product(url=url)
            session.merge(product)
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