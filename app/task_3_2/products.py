"""
Данные продуктов для задания 3.2
"""
from typing import List, Optional, Dict
from pydantic import BaseModel, Field


class Product(BaseModel):
    """Модель продукта"""
    product_id: int
    name: str
    category: str
    price: float = Field(..., ge=0)


# Пример данных
sample_products: List[Product] = [
    Product(product_id=123, name="Smartphone", category="Electronics", price=599.99),
    Product(product_id=456, name="Phone Case", category="Accessories", price=19.99),
    Product(product_id=789, name="Iphone", category="Electronics", price=1299.99),
    Product(product_id=101, name="Headphones", category="Accessories", price=99.99),
    Product(product_id=202, name="Smartwatch", category="Electronics", price=299.99),
]

products_db: Dict[int, Product] = {p.product_id: p for p in sample_products}


def get_product_by_id(product_id: int) -> Optional[Product]:
    return products_db.get(product_id)


def search_products(keyword: str, category: Optional[str] = None, limit: int = 10) -> List[Product]:
    results = []
    keyword_lower = keyword.lower()
    
    for product in products_db.values():
        if keyword_lower not in product.name.lower():
            continue
        if category and product.category.lower() != category.lower():
            continue
        results.append(product)
        if len(results) >= limit:
            break
    
    return results