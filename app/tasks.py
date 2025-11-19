import os
from celery import Celery
from app.database import SessionLocal
from app.models import Product, Webhook
import asyncio

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

celery = Celery(
    "worker",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND
)

celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

import csv
import requests
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import insert
from app.models import Product, Webhook
from app.database import DATABASE_URL

# Synchronous engine for Celery worker
sync_engine = create_engine(DATABASE_URL.replace("postgresql+asyncpg", "postgresql"))
SessionSync = sessionmaker(bind=sync_engine)

@celery.task(bind=True)
def process_csv_upload(self, file_path: str):
    total_rows = 0
    processed_rows = 0
    chunk_size = 1000
    
    # First pass to count rows
    with open(file_path, 'r', encoding='utf-8') as f:
        total_rows = sum(1 for _ in f) - 1  # Subtract header

    if total_rows <= 0:
        return {"status": "Failed", "reason": "Empty file"}

    session = SessionSync()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            batch = []
            
            for row in reader:
                product_data = {
                    "sku": row.get("sku", "").strip().lower(),
                    "name": row.get("name", "").strip(),
                    "description": row.get("description", "").strip(),
                    # CSV might not have is_active, default to True
                    "is_active": True 
                }
                
                if not product_data["sku"]:
                    continue
                    
                batch.append(product_data)
                
                if len(batch) >= chunk_size:
                    stmt = insert(Product).values(batch)
                    stmt = stmt.on_conflict_do_update(
                        index_elements=['sku'],
                        set_={
                            "name": stmt.excluded.name,
                            "description": stmt.excluded.description,
                            "is_active": stmt.excluded.is_active
                        }
                    )
                    session.execute(stmt)
                    session.commit()
                    
                    processed_rows += len(batch)
                    batch = []
                    
                    # Update progress
                    self.update_state(
                        state='PROGRESS',
                        meta={'current': processed_rows, 'total': total_rows, 'percent': int((processed_rows / total_rows) * 100)}
                    )

            # Process remaining
            if batch:
                stmt = insert(Product).values(batch)
                stmt = stmt.on_conflict_do_update(
                    index_elements=['sku'],
                    set_={
                        "name": stmt.excluded.name,
                        "description": stmt.excluded.description,
                        "is_active": stmt.excluded.is_active
                    }
                )
                session.execute(stmt)
                session.commit()
                processed_rows += len(batch)
                
        # Trigger Webhooks
        webhooks = session.query(Webhook).filter(Webhook.is_active == True).all()
        for webhook in webhooks:
            try:
                print(f"Triggering webhook: {webhook.url}")
                response = requests.post(webhook.url, json={"event": "import_complete", "processed": processed_rows}, timeout=5)
                print(f"Webhook response: {response.status_code}")
            except Exception as e:
                print(f"Webhook failed for {webhook.url}: {str(e)}")

    except Exception as e:
        session.rollback()
        return {"status": "Failed", "reason": str(e)}
    finally:
        session.close()
        # Cleanup file
        if os.path.exists(file_path):
            os.remove(file_path)

    return {"status": "Completed", "processed": processed_rows, "total": total_rows}
