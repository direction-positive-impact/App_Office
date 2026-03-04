from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List

@dataclass
class User:
    id: Optional[int] = None
    username: str = ''
    password_hash: str = ''
    role: str = 'Employé'
    full_name: str = ''
    email: Optional[str] = None
    is_active: bool = True
    created_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

@dataclass
class Category:
    id: Optional[int] = None
    name: str = ''
    description: Optional[str] = None
    created_at: Optional[datetime] = None

@dataclass
class Product:
    id: Optional[int] = None
    code: str = ''
    name: str = ''
    category_id: Optional[int] = None
    category_name: Optional[str] = None
    description: Optional[str] = None
    unit_price: float = 0.0
    quantity: int = 0
    min_stock: int = 5
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

@dataclass
class StockMovement:
    id: Optional[int] = None
    product_id: int = 0
    product_name: Optional[str] = None
    user_id: int = 0
    user_name: Optional[str] = None
    movement_type: str = ''
    quantity: int = 0
    previous_quantity: int = 0
    new_quantity: int = 0
    reference: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

@dataclass
class Sale:
    id: Optional[int] = None
    invoice_number: str = ''
    user_id: int = 0
    user_name: Optional[str] = None
    customer_name: Optional[str] = None
    total_amount: float = 0.0
    payment_method: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    items: List['SaleItem'] = None

@dataclass
class SaleItem:
    id: Optional[int] = None
    sale_id: int = 0
    product_id: int = 0
    product_name: Optional[str] = None
    quantity: int = 0
    unit_price: float = 0.0
    total_price: float = 0.0

@dataclass
class Settings:
    id: Optional[int] = None
    shop_name: str = 'Ma Boutique'
    shop_address: Optional[str] = None
    shop_phone: Optional[str] = None
    shop_email: Optional[str] = None
    tax_rate: float = 0.0
    currency: str = '€'
    low_stock_threshold: int = 5
    backup_enabled: bool = True
    backup_time: str = '23:00'
    theme_color: str = '#2196F3'
    logo_path: str = 'assets/default_logo.png'
    invoice_footer: Optional[str] = None
    updated_at: Optional[datetime] = None