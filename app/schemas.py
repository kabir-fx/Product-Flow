from pydantic import BaseModel
from typing import Optional, List

class ProductBase(BaseModel):
    sku: str
    name: str
    description: Optional[str] = None
    is_active: bool = True

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class ProductResponse(ProductBase):
    class Config:
        from_attributes = True

class WebhookBase(BaseModel):
    url: str
    event_type: str
    is_active: bool = True

class WebhookCreate(WebhookBase):
    pass

class WebhookUpdate(BaseModel):
    url: Optional[str] = None
    event_type: Optional[str] = None
    is_active: Optional[bool] = None

class WebhookResponse(WebhookBase):
    id: int

    class Config:
        from_attributes = True
