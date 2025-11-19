from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_db
from app.models import Webhook
from app.schemas import WebhookCreate, WebhookResponse, WebhookUpdate
from typing import List

router = APIRouter(
    prefix="/webhooks",
    tags=["webhooks"],
)

@router.get("/", response_model=List[WebhookResponse])
async def read_webhooks(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Webhook))
    return result.scalars().all()

@router.post("/", response_model=WebhookResponse)
async def create_webhook(webhook: WebhookCreate, db: AsyncSession = Depends(get_db)):
    db_webhook = Webhook(**webhook.dict())
    db.add(db_webhook)
    try:
        await db.commit()
        await db.refresh(db_webhook)
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Webhook URL already exists")
    return db_webhook

@router.delete("/{webhook_id}")
async def delete_webhook(webhook_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Webhook).where(Webhook.id == webhook_id))
    webhook = result.scalar_one_or_none()
    if not webhook:
        raise HTTPException(status_code=404, detail="Webhook not found")
        
    await db.delete(webhook)
    await db.commit()
    return {"message": "Webhook deleted"}

@router.put("/{webhook_id}", response_model=WebhookResponse)
async def update_webhook(webhook_id: int, webhook: WebhookUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Webhook).where(Webhook.id == webhook_id))
    db_webhook = result.scalar_one_or_none()
    
    if not db_webhook:
        raise HTTPException(status_code=404, detail="Webhook not found")
        
    update_data = webhook.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_webhook, key, value)
        
    try:
        await db.commit()
        await db.refresh(db_webhook)
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Webhook URL already exists")
        
    return db_webhook

@router.post("/{webhook_id}/test")
async def test_webhook(webhook_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Webhook).where(Webhook.id == webhook_id))
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(status_code=404, detail="Webhook not found")
        
    import requests
    try:
        response = requests.post(
            webhook.url, 
            json={"event": "test_event", "message": "This is a test trigger"}, 
            timeout=5
        )
        return {
            "status": "success", 
            "response_code": response.status_code,
            "response_time": response.elapsed.total_seconds()
        }
    except Exception as e:
        return {
            "status": "failure",
            "error": str(e)
        }
