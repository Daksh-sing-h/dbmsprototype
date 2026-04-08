from sqlalchemy import (
    Column, Integer, String, Text, Numeric, Boolean, Date, TIMESTAMP,
    ForeignKey, CheckConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(15))
    email = Column(String(100), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(10), nullable=False)
    status = Column(String(20), nullable=False)
    photo_url = Column(String(200))
    created_at = Column(TIMESTAMP, server_default=func.now())

    addresses = relationship("Address", back_populates="user")
    bank_details = relationship("UserPrivateBankDetail", back_populates="user", uselist=False)
    notifications = relationship("Notification", back_populates="user")
    cart_items = relationship("CartItem", back_populates="user")
    favorite_items = relationship("FavoriteItem", back_populates="user")


class Address(Base):
    __tablename__ = "addresses"

    address_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    type = Column(String(20), nullable=False)
    line1 = Column(String(100), nullable=False)
    street = Column(String(100))
    apartment = Column(String(50))
    city = Column(String(50))
    state = Column(String(50))
    pincode = Column(String(10))

    user = relationship("User", back_populates="addresses")


class FarmerProfile(Base):
    __tablename__ = "farmer_profiles"

    farmer_id = Column(Integer, ForeignKey("users.user_id"), primary_key=True)
    farmer_name = Column(String(100), nullable=False)
    nearest_warehouse_location = Column(String(200))
    farm_size = Column(Numeric(10, 2))
    verified = Column(Boolean)
    verification_status = Column(String(50))

    user = relationship("User")
    products = relationship("Product", back_populates="farmer")
    certificates = relationship("OrganicCertificate", back_populates="farmer")
    analytics = relationship("AnalyticsFarmer", back_populates="farmer")


class ConsumerProfile(Base):
    __tablename__ = "consumer_profiles"

    consumer_id = Column(Integer, ForeignKey("users.user_id"), primary_key=True)
    timestamps = Column(TIMESTAMP, server_default=func.now())

    user = relationship("User")
    analytics = relationship("AnalyticsConsumer", back_populates="consumer")


class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer, ForeignKey("farmer_profiles.farmer_id"))
    name = Column(String(100), nullable=False)
    description = Column(Text)
    category = Column(String(50), nullable=False)
    unit = Column(String(20), nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    stock_qty = Column(Integer, nullable=False)
    harvest_date = Column(Date)
    location = Column(String(100))
    rating = Column(Numeric(3, 2))
    primary_image_url = Column(String(200))
    status = Column(String(20), nullable=False)
    timestamps = Column(TIMESTAMP, server_default=func.now())

    farmer = relationship("FarmerProfile", back_populates="products")
    reviews = relationship("Review", back_populates="product", foreign_keys="Review.product_id", primaryjoin="Product.product_id==Review.product_id", viewonly=True)


class CartItem(Base):
    __tablename__ = "cart_items"

    cart_item_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    product_id = Column(Integer, ForeignKey("products.product_id"))
    variant_id = Column(Integer)
    quantity = Column(Integer, nullable=False)
    unit_price_snapshot = Column(Numeric(10, 2))

    user = relationship("User", back_populates="cart_items")
    product = relationship("Product")


class FavoriteItem(Base):
    __tablename__ = "favorite_items"

    favorite_item_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    product_id = Column(Integer, ForeignKey("products.product_id"))
    variant_id = Column(Integer)
    created_at = Column(TIMESTAMP, server_default=func.now())

    user = relationship("User", back_populates="favorite_items")
    product = relationship("Product")


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, autoincrement=True)
    consumer_id = Column(Integer, ForeignKey("consumer_profiles.consumer_id"))
    order_total = Column(Numeric(10, 2), nullable=False)
    discount_total = Column(Numeric(10, 2))
    tax_total = Column(Numeric(10, 2))
    delivery_fee_total = Column(Numeric(10, 2))
    status = Column(String(20), nullable=False)
    payment_method = Column(String(50))
    payment_status = Column(String(20))
    customer_name = Column(String(100))
    delivery_address_id = Column(Integer, ForeignKey("addresses.address_id"))
    delivery_address_text = Column(String(200))

    consumer = relationship("ConsumerProfile")
    order_farmers = relationship("OrderFarmer", back_populates="order")
    payments = relationship("Payment", back_populates="order")
    reviews = relationship("Review", back_populates="order")
    disputes = relationship("DisputeTicket", back_populates="order")


class OrderFarmer(Base):
    __tablename__ = "order_farmers"

    order_farmer_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    farmer_id = Column(Integer, ForeignKey("farmer_profiles.farmer_id"))
    sub_total = Column(Numeric(10, 2), nullable=False)
    discount_total = Column(Numeric(10, 2))
    tax_total = Column(Numeric(10, 2))
    delivery_fee = Column(Numeric(10, 2))
    grand_total = Column(Numeric(10, 2))
    status = Column(String(20), nullable=False)
    timestamps = Column(TIMESTAMP, server_default=func.now())

    order = relationship("Order", back_populates="order_farmers")
    farmer = relationship("FarmerProfile")
    order_items = relationship("OrderItem", back_populates="order_farmer")
    delivery = relationship("Delivery", back_populates="order_farmer", uselist=False)


class OrderItem(Base):
    __tablename__ = "order_items"

    order_item_id = Column(Integer, primary_key=True, autoincrement=True)
    order_farmer_id = Column(Integer, ForeignKey("order_farmers.order_farmer_id"))
    product_id = Column(Integer, ForeignKey("products.product_id"))
    variant_id = Column(Integer)
    quantity = Column(Integer, nullable=False)
    unit_price_at_purchase = Column(Numeric(10, 2))
    line_total = Column(Numeric(10, 2))

    order_farmer = relationship("OrderFarmer", back_populates="order_items")
    product = relationship("Product")


class Payment(Base):
    __tablename__ = "payments"

    payment_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    status = Column(String(20), nullable=False)
    method = Column(String(50))
    paid_at = Column(TIMESTAMP)
    timestamps = Column(TIMESTAMP, server_default=func.now())

    order = relationship("Order", back_populates="payments")


class Delivery(Base):
    __tablename__ = "deliveries"

    delivery_id = Column(Integer, primary_key=True, autoincrement=True)
    order_farmer_id = Column(Integer, ForeignKey("order_farmers.order_farmer_id"))
    scheduled_slot = Column(TIMESTAMP)
    partner_id = Column(Integer, ForeignKey("delivery_partners.partner_id"))
    status = Column(String(20), nullable=False)
    dispatched_at = Column(TIMESTAMP)
    delivered_at = Column(TIMESTAMP)

    order_farmer = relationship("OrderFarmer", back_populates="delivery")
    partner = relationship("DeliveryPartner")
    events = relationship("DeliveryEvent", back_populates="delivery")


class DeliveryEvent(Base):
    __tablename__ = "delivery_events"

    event_id = Column(Integer, primary_key=True, autoincrement=True)
    delivery_id = Column(Integer, ForeignKey("deliveries.delivery_id"))
    status = Column(String(20), nullable=False)
    event_time = Column(TIMESTAMP)
    location_text = Column(String(200))
    notes = Column(Text)

    delivery = relationship("Delivery", back_populates="events")


class DeliveryPartner(Base):
    __tablename__ = "delivery_partners"

    partner_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(15))
    email = Column(String(100))
    status = Column(String(20), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())


class Review(Base):
    __tablename__ = "reviews"

    review_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    order_farmer_id = Column(Integer, ForeignKey("order_farmers.order_farmer_id"))
    consumer_id = Column(Integer, ForeignKey("consumer_profiles.consumer_id"))
    farmer_id = Column(Integer, ForeignKey("farmer_profiles.farmer_id"))
    consumer_name = Column(String(100))
    consumer_avatar = Column(String(200))
    rating = Column(Numeric(3, 2), nullable=False)
    comment = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())
    product_id = Column(Integer, ForeignKey("products.product_id"))

    order = relationship("Order", back_populates="reviews")
    consumer = relationship("ConsumerProfile")
    farmer = relationship("FarmerProfile")
    product = relationship("Product", foreign_keys=[product_id], viewonly=True)


class Notification(Base):
    __tablename__ = "notifications"

    notification_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    type = Column(String(20), nullable=False)
    title = Column(String(100))
    message = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())
    read_flag = Column(Boolean, default=False)

    user = relationship("User", back_populates="notifications")


class Conversation(Base):
    __tablename__ = "conversations"

    conversation_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    consumer_id = Column(Integer, ForeignKey("consumer_profiles.consumer_id"))
    farmer_id = Column(Integer, ForeignKey("farmer_profiles.farmer_id"))
    status = Column(String(20), nullable=False)

    messages = relationship("Message", back_populates="conversation")


class Message(Base):
    __tablename__ = "messages"

    message_id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(Integer, ForeignKey("conversations.conversation_id"))
    sender_user_id = Column(Integer, ForeignKey("users.user_id"))
    message_type = Column(String(20), nullable=False)
    body = Column(Text)
    media_url = Column(String(200))
    created_at = Column(TIMESTAMP, server_default=func.now())
    read_at = Column(TIMESTAMP)

    conversation = relationship("Conversation", back_populates="messages")
    sender = relationship("User")


class DisputeTicket(Base):
    __tablename__ = "dispute_tickets"

    dispute_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    raised_by = Column(Integer, ForeignKey("users.user_id"))
    reason = Column(Text)
    status = Column(String(20), nullable=False)
    admin_notes = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    order = relationship("Order", back_populates="disputes")
    user = relationship("User")


class CropAdvisory(Base):
    __tablename__ = "crop_advisories"

    advisory_id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(100))
    crop_tag = Column(String(50))
    season_tag = Column(String(50))
    region_tag = Column(String(50))
    content = Column(Text)
    created_by = Column(Integer, ForeignKey("users.user_id"))
    created_at = Column(TIMESTAMP, server_default=func.now())


class GovernmentScheme(Base):
    __tablename__ = "government_schemes"

    scheme_id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(100))
    eligibility = Column(Text)
    benefits = Column(Text)
    application_steps = Column(Text)
    lastdate_apply = Column(Date)


class OrganicCertificate(Base):
    __tablename__ = "organic_certificates"

    cert_id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer, ForeignKey("farmer_profiles.farmer_id"))
    cert_number = Column(String(50))
    issuing_body = Column(String(100))
    issue_date = Column(Date)
    expiry_date = Column(Date)
    status = Column(String(20), nullable=False)

    farmer = relationship("FarmerProfile", back_populates="certificates")


class AnalyticsFarmer(Base):
    __tablename__ = "analytics_farmer"

    analytics_id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer, ForeignKey("farmer_profiles.farmer_id"))
    product_history = Column(Text)
    total_earn = Column(Numeric(10, 2))
    total_order = Column(Integer)
    timestamp = Column(TIMESTAMP, server_default=func.now())

    farmer = relationship("FarmerProfile", back_populates="analytics")


class AnalyticsConsumer(Base):
    __tablename__ = "analytics_consumer"

    analytics_id = Column(Integer, primary_key=True, autoincrement=True)
    consumer_id = Column(Integer, ForeignKey("consumer_profiles.consumer_id"))
    order_history = Column(Text)
    total_spend = Column(Numeric(10, 2))
    total_order = Column(Integer)

    consumer = relationship("ConsumerProfile", back_populates="analytics")


class UserPrivateBankDetail(Base):
    __tablename__ = "user_private_bank_details"

    user_id = Column(Integer, ForeignKey("users.user_id"), primary_key=True)
    account_holder_name = Column(String(100))
    account_number = Column(String(20))
    ifsc_code = Column(String(20))
    bank_name = Column(String(100))
    updated_at = Column(TIMESTAMP)

    user = relationship("User", back_populates="bank_details")
