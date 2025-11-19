from sqlalchemy import Column, Integer, String, Boolean, Text
from app.database import Base

class Product(Base):
    __tablename__ = "products"

    sku = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(Text)
    is_active = Column(Boolean, default=True)

class Webhook(Base):
    __tablename__ = "webhooks"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, unique=True, index=True)
    event_type = Column(String)  # e.g., "import_complete"
    is_active = Column(Boolean, default=True)
