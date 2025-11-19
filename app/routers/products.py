from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete, or_
from app.database import get_db
from app.models import Product
from app.schemas import ProductCreate, ProductUpdate, ProductResponse
from app.tasks import process_csv_upload, celery
from typing import List, Optional

router = APIRouter(
    prefix="/products",
    tags=["products"],
)

@router.post("/upload")
async def upload_products(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Invalid file format. Please upload a CSV file.")
    
    content = await file.read()
    
    # Pass content to Celery task
    # Saving locally to avoid passing large bytes through Redis
    import os
    os.makedirs("temp", exist_ok=True)
    file_path = f"temp/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(content)
        
    task = process_csv_upload.delay(file_path)
    return {"task_id": task.id, "message": "Upload started"}

@router.get("/upload/{task_id}")
async def get_upload_status(task_id: str):
    task_result = celery.AsyncResult(task_id)
    return {
        "task_id": task_id,
        "status": task_result.status,
        "result": task_result.result
    }

@router.get("/", response_model=List[ProductResponse])
async def read_products(
    skip: int = 0, 
    limit: int = 100, 
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(Product)
    
    if search:
        search_term = f"%{search}%"
        sku_search = search.lower()
        
        query = query.where(
            or_(
                Product.sku.ilike(sku_search),
                Product.name.ilike(search_term),
                Product.description.ilike(search_term)
            )
        )
        
    if is_active is not None:
        query = query.where(Product.is_active == is_active)
        
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

@router.post("/", response_model=ProductResponse)
async def create_product(product: ProductCreate, db: AsyncSession = Depends(get_db)):
    # Normalize SKU
    product.sku = product.sku.lower()
    db_product = Product(**product.dict())
    db.add(db_product)
    try:
        await db.commit()
        await db.refresh(db_product)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Product already exists")
    return db_product

@router.put("/{sku}", response_model=ProductResponse)
async def update_product(sku: str, product: ProductUpdate, db: AsyncSession = Depends(get_db)):
    sku = sku.lower()
    query = select(Product).where(Product.sku == sku)
    result = await db.execute(query)
    db_product = result.scalar_one_or_none()
    
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_product, key, value)
        
    await db.commit()
    await db.refresh(db_product)
    return db_product

@router.delete("/{sku}")
async def delete_product(sku: str, db: AsyncSession = Depends(get_db)):
    sku = sku.lower()
    query = select(Product).where(Product.sku == sku)
    result = await db.execute(query)
    db_product = result.scalar_one_or_none()
    
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
        
    await db.delete(db_product)
    await db.commit()
    return {"message": "Product deleted"}

@router.delete("/")
async def delete_all_products(db: AsyncSession = Depends(get_db)):
    await db.execute(delete(Product))
    await db.commit()
    return {"message": "All products deleted"}
