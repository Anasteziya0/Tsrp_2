"""
Задание 3.2: Работа с продуктами
"""
from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional
from app.task_3_2.products import get_product_by_id, search_products, Product

router = APIRouter(prefix="/3.2", tags=["Задание 3.2"])


@router.get("/product/{product_id}", response_model=Product)
async def get_product(product_id: int):
    """Получение продукта по ID"""
    product = get_product_by_id(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {product_id} not found"
        )
    return product


@router.get("/products/search", response_model=list[Product])
async def search_products_endpoint(
    keyword: str = Query(..., min_length=1),
    category: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=50)
):
    """Поиск продуктов"""
    return search_products(keyword, category, limit)