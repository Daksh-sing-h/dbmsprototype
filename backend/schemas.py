from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal


# ── Auth ──
class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    name: str
    phone: Optional[str] = None
    email: str
    password: str
    role: str  # FARMER or CONSUMER
    city: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    role: str
    name: str


# ── User ──
class UserOut(BaseModel):
    user_id: int
    name: str
    phone: Optional[str] = None
    email: str
    role: str
    status: str
    photo_url: Optional[str] = None
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    photo_url: Optional[str] = None


# ── Address ──
class AddressOut(BaseModel):
    address_id: int
    user_id: Optional[int] = None
    type: str
    line1: str
    street: Optional[str] = None
    apartment: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    class Config:
        from_attributes = True


# ── Farmer Profile ──
class FarmerProfileOut(BaseModel):
    farmer_id: int
    farmer_name: str
    nearest_warehouse_location: Optional[str] = None
    farm_size: Optional[float] = None
    verified: Optional[bool] = None
    verification_status: Optional[str] = None
    class Config:
        from_attributes = True


# ── Product ──
class ProductOut(BaseModel):
    product_id: int
    farmer_id: Optional[int] = None
    name: str
    description: Optional[str] = None
    category: str
    unit: str
    price: float
    stock_qty: int
    harvest_date: Optional[date] = None
    location: Optional[str] = None
    rating: Optional[float] = None
    primary_image_url: Optional[str] = None
    status: str
    farmer_name: Optional[str] = None
    class Config:
        from_attributes = True

class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category: str
    unit: str
    price: float
    stock_qty: int
    harvest_date: Optional[date] = None
    location: Optional[str] = None

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    unit: Optional[str] = None
    price: Optional[float] = None
    stock_qty: Optional[int] = None
    status: Optional[str] = None


# ── Cart ──
class CartItemOut(BaseModel):
    cart_item_id: int
    user_id: Optional[int] = None
    product_id: Optional[int] = None
    quantity: int
    unit_price_snapshot: Optional[float] = None
    product_name: Optional[str] = None
    product_category: Optional[str] = None
    product_unit: Optional[str] = None
    product_image: Optional[str] = None
    product_stock_qty: Optional[int] = None
    class Config:
        from_attributes = True

class CartItemCreate(BaseModel):
    product_id: int
    quantity: int

class CartItemUpdate(BaseModel):
    quantity: int


# ── Order ──
class OrderItemOut(BaseModel):
    order_item_id: int
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    quantity: int
    unit_price_at_purchase: Optional[float] = None
    line_total: Optional[float] = None
    class Config:
        from_attributes = True

class OrderFarmerOut(BaseModel):
    order_farmer_id: int
    farmer_id: Optional[int] = None
    farmer_name: Optional[str] = None
    sub_total: float
    discount_total: Optional[float] = None
    tax_total: Optional[float] = None
    delivery_fee: Optional[float] = None
    grand_total: Optional[float] = None
    status: str
    items: List[OrderItemOut] = []
    class Config:
        from_attributes = True

class OrderOut(BaseModel):
    order_id: int
    consumer_id: Optional[int] = None
    order_total: float
    discount_total: Optional[float] = None
    tax_total: Optional[float] = None
    delivery_fee_total: Optional[float] = None
    status: str
    payment_method: Optional[str] = None
    payment_status: Optional[str] = None
    customer_name: Optional[str] = None
    order_farmers: List[OrderFarmerOut] = []
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    payment_method: str
    delivery_address_id: Optional[int] = None


# ── Review ──
class ReviewOut(BaseModel):
    review_id: int
    order_id: Optional[int] = None
    consumer_id: Optional[int] = None
    farmer_id: Optional[int] = None
    consumer_name: Optional[str] = None
    rating: float
    comment: Optional[str] = None
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class ReviewCreate(BaseModel):
    order_id: int
    order_farmer_id: int
    farmer_id: int
    rating: float
    comment: Optional[str] = None


# ── Notification ──
class NotificationOut(BaseModel):
    notification_id: int
    type: str
    title: Optional[str] = None
    message: Optional[str] = None
    created_at: Optional[datetime] = None
    read_flag: Optional[bool] = False
    class Config:
        from_attributes = True


# ── Delivery ──
class DeliveryEventOut(BaseModel):
    event_id: int
    status: str
    event_time: Optional[datetime] = None
    location_text: Optional[str] = None
    notes: Optional[str] = None
    class Config:
        from_attributes = True

class DeliveryOut(BaseModel):
    delivery_id: int
    order_farmer_id: Optional[int] = None
    scheduled_slot: Optional[datetime] = None
    partner_name: Optional[str] = None
    status: str
    dispatched_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    events: List[DeliveryEventOut] = []
    class Config:
        from_attributes = True


# ── Dispute ──
class DisputeOut(BaseModel):
    dispute_id: int
    order_id: Optional[int] = None
    raised_by: Optional[int] = None
    raised_by_name: Optional[str] = None
    reason: Optional[str] = None
    status: str
    admin_notes: Optional[str] = None
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class DisputeCreate(BaseModel):
    order_id: int
    reason: str

class DisputeUpdate(BaseModel):
    status: Optional[str] = None
    admin_notes: Optional[str] = None


# ── Analytics ──
class FarmerAnalyticsOut(BaseModel):
    analytics_id: int
    farmer_id: Optional[int] = None
    total_earn: Optional[float] = None
    total_order: Optional[int] = None
    timestamp: Optional[datetime] = None
    class Config:
        from_attributes = True

class ConsumerAnalyticsOut(BaseModel):
    analytics_id: int
    consumer_id: Optional[int] = None
    total_spend: Optional[float] = None
    total_order: Optional[int] = None
    class Config:
        from_attributes = True


# ── Government Schemes ──
class SchemeOut(BaseModel):
    scheme_id: int
    title: Optional[str] = None
    eligibility: Optional[str] = None
    benefits: Optional[str] = None
    application_steps: Optional[str] = None
    lastdate_apply: Optional[date] = None
    class Config:
        from_attributes = True


# ── Crop Advisory ──
class AdvisoryOut(BaseModel):
    advisory_id: int
    title: Optional[str] = None
    crop_tag: Optional[str] = None
    season_tag: Optional[str] = None
    region_tag: Optional[str] = None
    content: Optional[str] = None
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True


# ── Certificate ──
class CertificateOut(BaseModel):
    cert_id: int
    farmer_id: Optional[int] = None
    cert_number: Optional[str] = None
    issuing_body: Optional[str] = None
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    status: str
    class Config:
        from_attributes = True


# ── Favorite ──
class FavoriteOut(BaseModel):
    favorite_item_id: int
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    product_price: Optional[float] = None
    product_category: Optional[str] = None
    product_image: Optional[str] = None
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class FavoriteCreate(BaseModel):
    product_id: int


# ── Bank Details ──
class BankDetailOut(BaseModel):
    account_holder_name: Optional[str] = None
    account_number: Optional[str] = None
    ifsc_code: Optional[str] = None
    bank_name: Optional[str] = None
    class Config:
        from_attributes = True
