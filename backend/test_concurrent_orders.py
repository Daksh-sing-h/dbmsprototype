"""
============================================================
Task 6: Database Transactions — Conflicting Concurrent Orders
============================================================
This script demonstrates how our transaction design handles
the race condition when TWO users try to buy the SAME product
simultaneously, and there is NOT enough stock for both.

Scenario
--------
  Product "Allu" (product_id=13) has 10 units in stock.
  • User A (thread-1) tries to buy 7 units
  • User B (thread-2) tries to buy 7 units  (total demand = 14 > 10)

Without proper locking, both users would see stock=10,
both would pass the check, and the stock would go negative.

With SELECT … FOR UPDATE (row-level locking):
  1. Thread-1 acquires an exclusive lock on the product row.
  2. Thread-2 BLOCKS, waiting for the lock.
  3. Thread-1 validates stock (10 >= 7 ✓), inserts order items,
     the AFTER INSERT trigger deducts stock (10 → 3), and commits.
  4. Lock is released. Thread-2 resumes and re-reads the row.
  5. Thread-2 sees stock=3, checks 3 >= 7 → FAILS → returns 409.
  6. Stock remains at 3. No overselling!

Usage:  python test_concurrent_orders.py
============================================================
"""

import threading
import time
import pymysql
from decimal import Decimal

DB_CONFIG = dict(
    host="localhost",
    user="root",
    password="daksh0169",
    database="Farm2Table",
    autocommit=False,            # manual transaction control
)

PRODUCT_ID = 13                  # Allu
QUANTITY_PER_USER = 7            # each user tries to buy 7
CONSUMER_ID_A = 5                # Amit Sharma
CONSUMER_ID_B = 6                # Priya Verma

results = {}                     # thread name → outcome


def show_stock(label: str):
    """Helper: read current stock outside any transaction."""
    conn = pymysql.connect(**{**DB_CONFIG, "autocommit": True})
    cur = conn.cursor()
    cur.execute("SELECT stock_qty FROM products WHERE product_id = %s", (PRODUCT_ID,))
    stock = cur.fetchone()[0]
    conn.close()
    print(f"  📦 [{label}] Current stock for product {PRODUCT_ID}: {stock}")
    return stock


def simulate_order(thread_name: str, consumer_id: int, delay_before_commit: float = 0):
    """
    Simulate the exact same transaction our FastAPI endpoint performs,
    but using raw SQL so we can add deliberate delays to demonstrate
    the locking behaviour.
    """
    conn = pymysql.connect(**DB_CONFIG)
    cur = conn.cursor()
    try:
        print(f"\n🔄 [{thread_name}] Starting transaction…")

        # ── Step 1: SELECT … FOR UPDATE (acquire row-level lock) ─────
        print(f"🔒 [{thread_name}] Acquiring lock (SELECT … FOR UPDATE)…")
        cur.execute(
            "SELECT product_id, stock_qty, price, farmer_id "
            "FROM products WHERE product_id = %s FOR UPDATE",
            (PRODUCT_ID,)
        )
        row = cur.fetchone()
        product_id, stock_qty, price, farmer_id = row
        print(f"🔒 [{thread_name}] Lock acquired! stock_qty = {stock_qty}")

        # ── Step 2: Validate stock ───────────────────────────────────
        if stock_qty < QUANTITY_PER_USER:
            print(f"❌ [{thread_name}] INSUFFICIENT STOCK! "
                  f"Need {QUANTITY_PER_USER}, only {stock_qty} available.")
            conn.rollback()
            results[thread_name] = f"FAILED — only {stock_qty} in stock"
            return

        print(f"✅ [{thread_name}] Stock check passed ({stock_qty} >= {QUANTITY_PER_USER})")

        # (Artificial delay to widen the race window for demonstration)
        if delay_before_commit:
            print(f"⏳ [{thread_name}] Holding lock for {delay_before_commit}s…")
            time.sleep(delay_before_commit)

        # ── Step 3: Create order & order_farmer (simplified) ─────────
        cur.execute(
            "INSERT INTO orders "
            "(consumer_id, order_total, status, payment_method, payment_status, customer_name) "
            "VALUES (%s, %s, 'PLACED', 'COD', 'PAID', %s)",
            (consumer_id, float(price * QUANTITY_PER_USER), f"TestUser_{thread_name}")
        )
        order_id = cur.lastrowid

        cur.execute(
            "INSERT INTO order_farmers "
            "(order_id, farmer_id, sub_total, discount_total, tax_total, delivery_fee, grand_total, status) "
            "VALUES (%s, %s, %s, 0, 0, 0, %s, 'CONFIRMED')",
            (order_id, farmer_id,
             float(price * QUANTITY_PER_USER),
             float(price * QUANTITY_PER_USER))
        )
        order_farmer_id = cur.lastrowid

        # ── Step 4: Insert order_item — triggers fire here! ─────────
        #   BEFORE INSERT trigger: re-checks stock (still valid because
        #       we haven't deducted in the app; trigger reads same locked row)
        #   AFTER INSERT trigger:  deducts stock automatically
        cur.execute(
            "INSERT INTO order_items "
            "(order_farmer_id, product_id, quantity, unit_price_at_purchase, line_total) "
            "VALUES (%s, %s, %s, %s, %s)",
            (order_farmer_id, product_id, QUANTITY_PER_USER,
             float(price), float(price * QUANTITY_PER_USER))
        )

        # ── Step 5: Commit ───────────────────────────────────────────
        conn.commit()
        print(f"✅ [{thread_name}] ORDER PLACED SUCCESSFULLY! "
              f"(order_id={order_id}, qty={QUANTITY_PER_USER})")
        results[thread_name] = f"SUCCESS — order_id={order_id}"

    except pymysql.err.OperationalError as e:
        code, msg = e.args
        print(f"❌ [{thread_name}] TRIGGER BLOCKED: ({code}) {msg}")
        conn.rollback()
        results[thread_name] = f"BLOCKED BY TRIGGER — {msg}"
    except Exception as e:
        print(f"❌ [{thread_name}] ERROR: {e}")
        conn.rollback()
        results[thread_name] = f"ERROR — {e}"
    finally:
        conn.close()


def main():
    print("=" * 70)
    print("  TASK 6 — Concurrent Transaction Demo: Race Condition Prevention")
    print("=" * 70)

    initial_stock = show_stock("BEFORE")
    print(f"\n  Scenario: Two users each try to buy {QUANTITY_PER_USER} units.")
    print(f"  Total demand: {QUANTITY_PER_USER * 2}  |  Available: {initial_stock}")
    if QUANTITY_PER_USER * 2 > initial_stock:
        print(f"  ⚠️  Demand ({QUANTITY_PER_USER * 2}) > Stock ({initial_stock}) — "
              "one order MUST fail!\n")

    # ── Launch two threads simultaneously ────────────────────────────
    t1 = threading.Thread(target=simulate_order, args=("User_A", CONSUMER_ID_A, 2))  # holds lock 2s
    t2 = threading.Thread(target=simulate_order, args=("User_B", CONSUMER_ID_B, 0))

    t1.start()
    time.sleep(0.3)      # slight offset so User_A grabs the lock first
    t2.start()

    t1.join()
    t2.join()

    # ── Results ──────────────────────────────────────────────────────
    final_stock = show_stock("AFTER")

    print("\n" + "=" * 70)
    print("  RESULTS SUMMARY")
    print("=" * 70)
    for name, outcome in results.items():
        print(f"  {name}: {outcome}")
    print(f"\n  Stock before: {initial_stock}")
    print(f"  Stock after : {final_stock}")

    if final_stock >= 0:
        print("\n  ✅ NO OVERSELLING — Transaction isolation worked correctly!")
    else:
        print("\n  ❌ OVERSELLING DETECTED — Transactions did NOT prevent the race!")

    print("=" * 70)


if __name__ == "__main__":
    main()
