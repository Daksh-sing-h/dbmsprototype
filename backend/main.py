from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import auth, users, products, cart, orders, farmers, consumers, reviews, deliveries, notifications, disputes, schemes, admin

app = FastAPI(title="Farm2Table API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(farmers.router)
app.include_router(consumers.router)
app.include_router(reviews.router)
app.include_router(deliveries.router)
app.include_router(notifications.router)
app.include_router(disputes.router)
app.include_router(schemes.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {"message": "Farm2Table API is running"}


@app.get("/api/stats")
def get_stats():
    from database import SessionLocal
    from models import User, Product, Order, FarmerProfile, DisputeTicket
    db = SessionLocal()
    try:
        return {
            "total_users": db.query(User).count(),
            "total_farmers": db.query(FarmerProfile).count(),
            "total_products": db.query(Product).count(),
            "total_orders": db.query(Order).count(),
            "open_disputes": db.query(DisputeTicket).filter(DisputeTicket.status == "OPEN").count(),
        }
    finally:
        db.close()
