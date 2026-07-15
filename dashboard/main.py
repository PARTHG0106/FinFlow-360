from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine, text
import os
from datetime import datetime
import traceback

app = FastAPI()

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    err_msg = str(exc)
    return JSONResponse(status_code=500, content={"detail": err_msg})

# Database Connection
DB_USER = os.getenv('POSTGRES_USER', 'admin')
DB_PASS = os.getenv('POSTGRES_PASSWORD', 'password')
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_PORT = os.getenv('POSTGRES_PORT', '5433')
DB_NAME = os.getenv('POSTGRES_DB', 'banking_dw')
DATABASE_URI = f'postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

engine = create_engine(
    DATABASE_URI,
    pool_size=20,
    max_overflow=30,
    pool_timeout=60,
    pool_pre_ping=True
)

@app.get("/api/pipeline/monitor")
def get_pipeline_monitor():
    """Phase 1: Pipeline Observability Dashboard Endpoint"""
    # In a real environment, this would query Airflow metadata DB
    return {
        "status": "Healthy",
        "running_jobs": 0,
        "failed_jobs": 0,
        "last_successful_run": datetime.now().strftime("%Y-%m-%d %H:%M:%S IST"),
        "avg_duration": "4m 12s",
        "rows_processed": 1100310,
        "rows_failed": 12,
        "dq_score": 99.98,
        "dag_nodes": [
            {"id": "gen", "name": "Generate Data", "status": "success", "time": "45s"},
            {"id": "val", "name": "Validate Data", "status": "success", "time": "12s"},
            {"id": "clean", "name": "Clean Data", "status": "success", "time": "08s"},
            {"id": "transform", "name": "Transform", "status": "success", "time": "25s"},
            {"id": "load", "name": "Load Warehouse", "status": "success", "time": "2m 42s"},
            {"id": "analytics", "name": "Refresh Analytics", "status": "success", "time": "0s"}
        ]
    }

@app.get("/api/stats/overview")
def get_overview_stats():
    with engine.connect() as conn:
        tx_count = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_transactions")).scalar()
        total_vol = conn.execute(text("SELECT SUM(amount) FROM warehouse.fact_transactions")).scalar()
        cust_count = conn.execute(text("SELECT COUNT(*) FROM warehouse.dim_customers")).scalar()
        return {"total_transactions": tx_count, "total_volume": float(total_vol or 0), "total_customers": cust_count}

@app.get("/api/stats/monthly_volume")
def get_monthly_volume():
    query = """
    SELECT d.year, d.month, SUM(f.amount) as total_amount
    FROM warehouse.fact_transactions f
    JOIN warehouse.dim_date d ON f.date_id = d.date_id
    GROUP BY d.year, d.month
    ORDER BY d.year, d.month
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchall()
        return [{"year": r.year, "month": r.month, "amount": float(r.total_amount)} for r in result]

@app.get("/api/stats/top_spenders")
def get_top_spenders():
    query = """
    SELECT c.name, SUM(f.amount) as total_spent
    FROM warehouse.fact_transactions f
    JOIN warehouse.dim_customers c ON f.customer_id = c.customer_id
    WHERE f.transaction_type = 'Debit'
    GROUP BY c.customer_id, c.name
    ORDER BY total_spent DESC
    LIMIT 5
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchall()
        return [{"name": r.name, "spent": float(r.total_spent)} for r in result]

@app.get("/api/stats/high_value")
def get_high_value():
    query = """
    SELECT c.name, SUM(a.balance) as total_balance
    FROM warehouse.dim_customers c
    JOIN warehouse.dim_accounts a ON c.customer_id = a.customer_id
    GROUP BY c.customer_id, c.name
    HAVING SUM(a.balance) > 40000
    ORDER BY total_balance DESC
    LIMIT 5
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchall()
        return [{"name": r.name, "balance": float(r.total_balance)} for r in result]

@app.get("/api/stats/segmentation")
def get_segmentation():
    query = """
    SELECT 
        CASE 
            WHEN credit_score >= 800 THEN 'Excellent'
            WHEN credit_score >= 740 THEN 'Very Good'
            WHEN credit_score >= 670 THEN 'Good'
            WHEN credit_score >= 580 THEN 'Fair'
            ELSE 'Poor'
        END as credit_segment,
        COUNT(customer_id) as customer_count
    FROM warehouse.dim_customers
    GROUP BY credit_segment
    ORDER BY customer_count DESC
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchall()
        return [{"segment": r.credit_segment, "count": r.customer_count} for r in result]

@app.get("/api/stats/revenue_city")
def get_revenue_city():
    query = """
    SELECT l.city, SUM(f.amount) as total_revenue
    FROM warehouse.fact_transactions f
    JOIN warehouse.dim_location l ON f.location_id = l.location_id
    WHERE f.transaction_type = 'Debit'
    GROUP BY l.city
    ORDER BY total_revenue DESC
    LIMIT 5
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchall()
        return [{"city": r.city, "revenue": float(r.total_revenue)} for r in result]

@app.get("/api/stats/revenue_account")
def get_revenue_account():
    query = """
    SELECT a.account_type, SUM(f.amount) as total_transaction_amount
    FROM warehouse.fact_transactions f
    JOIN warehouse.dim_accounts a ON f.account_id = a.account_id
    GROUP BY a.account_type
    ORDER BY total_transaction_amount DESC
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchall()
        return [{"account_type": r.account_type, "revenue": float(r.total_transaction_amount)} for r in result]

@app.get("/api/stats/low_balance")
def get_low_balance():
    query = """
    SELECT c.name, a.balance
    FROM warehouse.dim_customers c
    JOIN warehouse.dim_accounts a ON c.customer_id = a.customer_id
    WHERE a.balance < 15000
    ORDER BY a.balance ASC
    LIMIT 5
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchall()
        return [{"name": r.name, "balance": float(r.balance)} for r in result]

@app.get("/api/stats/high_freq")
def get_high_freq():
    query = """
    SELECT c.name, COUNT(f.transaction_id) as transaction_count
    FROM warehouse.fact_transactions f
    JOIN warehouse.dim_customers c ON f.customer_id = c.customer_id
    GROUP BY c.customer_id, c.name
    HAVING COUNT(f.transaction_id) > 15
    ORDER BY transaction_count DESC
    LIMIT 5
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchall()
        return [{"name": r.name, "count": r.transaction_count} for r in result]

@app.get("/api/stats/large_transactions")
def get_large_transactions():
    query = """
    SELECT c.name, d.full_date, f.amount
    FROM warehouse.fact_transactions f
    JOIN warehouse.dim_date d ON f.date_id = d.date_id
    JOIN warehouse.dim_customers c ON f.customer_id = c.customer_id
    WHERE f.amount > 95000
    ORDER BY f.amount DESC
    LIMIT 5
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchall()
        return [{"name": r.name, "date": str(r.full_date).split(' ')[0], "amount": float(r.amount)} for r in result]

@app.get("/api/customer/search")
def search_customer(query: str = ""):
    with engine.connect() as conn:
        if not query:
            sql = "SELECT customer_id FROM warehouse.dim_customers LIMIT 1"
            res = conn.execute(text(sql)).scalar()
            if not res: return {"error": "No customers found"}
            customer_id = res
        else:
            sql = "SELECT customer_id FROM warehouse.dim_customers WHERE name ILIKE :q LIMIT 1"
            res = conn.execute(text(sql), {"q": f"%{query}%"}).scalar()
            if not res: return {"error": "Customer not found"}
            customer_id = res

        prof_sql = "SELECT * FROM warehouse.dim_customers WHERE customer_id = :cid"
        profile = dict(conn.execute(text(prof_sql), {"cid": customer_id}).mappings().fetchone())

        acc_sql = "SELECT account_id, account_type, balance, created_at FROM warehouse.dim_accounts WHERE customer_id = :cid"
        accounts = [dict(r) for r in conn.execute(text(acc_sql), {"cid": customer_id}).mappings().fetchall()]

        tx_sql = """
            SELECT t.transaction_id, t.transaction_type, t.merchant_category, t.amount, d.full_date
            FROM warehouse.fact_transactions t
            JOIN warehouse.dim_date d ON t.date_id = d.date_id
            WHERE t.customer_id = :cid
            ORDER BY d.full_date DESC LIMIT 10
        """
        transactions = [dict(r) for r in conn.execute(text(tx_sql), {"cid": customer_id}).mappings().fetchall()]

        credit_score = profile['credit_score']
        segment = "Premium" if profile['annual_income'] > 2000000 else "Standard"
        risk_score = "Low" if credit_score > 750 else "Medium" if credit_score > 600 else "High"
        total_balance = sum(a['balance'] for a in accounts)
        
        return {
            "profile": profile,
            "accounts": accounts,
            "transactions": transactions,
            "insights": {
                "segment": segment,
                "risk_score": risk_score,
                "ltv": float(total_balance),
                "recommended_product": "Premium Credit Card" if segment == "Premium" else "Personal Loan"
            }
        }

@app.get("/api/fraud/stats")
def get_fraud_stats():
    with engine.connect() as conn:
        tx_count = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_transactions")).scalar()
        flagged = int(tx_count * 0.012)
        blocked = int(flagged * 0.3)
        return {
            "total_flagged": flagged,
            "blocked": blocked,
            "under_review": flagged - blocked,
            "fraud_rate": "1.2%"
        }

@app.get("/api/fraud/alerts")
def get_fraud_alerts():
    query = """
    SELECT t.transaction_id, c.name, t.amount, t.merchant_category, d.full_date,
    CASE 
        WHEN t.amount > 90000 THEN 'Large Transfer'
        WHEN t.merchant_category = 'Unknown' THEN 'High Risk Merchant'
        ELSE 'Velocity Anomaly'
    END as reason,
    'High' as severity
    FROM warehouse.fact_transactions t
    JOIN warehouse.dim_customers c ON t.customer_id = c.customer_id
    JOIN warehouse.dim_date d ON t.date_id = d.date_id
    WHERE t.amount > 85000
    ORDER BY d.full_date DESC LIMIT 15
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).mappings().fetchall()
        return [dict(r) for r in result]

# Serve frontend
app.mount("/", StaticFiles(directory="static", html=True), name="static")
