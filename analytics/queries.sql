-- Customer Analytics

-- 1. Top spending customers
SELECT 
    c.customer_id, 
    c.name, 
    SUM(f.amount) as total_spent
FROM warehouse.fact_transactions f
JOIN warehouse.dim_customers c ON f.customer_id = c.customer_id
WHERE f.transaction_type = 'Debit'
GROUP BY c.customer_id, c.name
ORDER BY total_spent DESC
LIMIT 10;

-- 2. High-value customers (Balance > 40000)
SELECT 
    c.customer_id, 
    c.name, 
    SUM(a.balance) as total_balance
FROM warehouse.dim_customers c
JOIN warehouse.dim_accounts a ON c.customer_id = a.customer_id
GROUP BY c.customer_id, c.name
HAVING SUM(a.balance) > 40000
ORDER BY total_balance DESC;

-- 3. Customer segmentation by credit score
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
ORDER BY customer_count DESC;


-- Banking Analytics

-- 4. Monthly transaction volume
SELECT 
    d.year, 
    d.month, 
    COUNT(f.transaction_id) as transaction_volume,
    SUM(f.amount) as total_volume_amount
FROM warehouse.fact_transactions f
JOIN warehouse.dim_date d ON f.date_id = d.date_id
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

-- 5. Revenue by city (Assuming debit transactions represent merchant revenue, or credit represents bank inflow)
SELECT 
    l.city, 
    SUM(f.amount) as total_revenue
FROM warehouse.fact_transactions f
JOIN warehouse.dim_location l ON f.location_id = l.location_id
WHERE f.transaction_type = 'Debit'
GROUP BY l.city
ORDER BY total_revenue DESC
LIMIT 10;

-- 6. Revenue by account type
SELECT 
    a.account_type, 
    SUM(f.amount) as total_transaction_amount
FROM warehouse.fact_transactions f
JOIN warehouse.dim_accounts a ON f.account_id = a.account_id
GROUP BY a.account_type
ORDER BY total_transaction_amount DESC;


-- Risk Analytics

-- 7. Customers with low balances (e.g., < 500)
SELECT 
    c.customer_id, 
    c.name, 
    a.account_id,
    a.balance
FROM warehouse.dim_customers c
JOIN warehouse.dim_accounts a ON c.customer_id = a.customer_id
WHERE a.balance < 500;

-- 8. High transaction frequency customers (More than 50 transactions per month)
SELECT 
    f.customer_id, 
    d.year, 
    d.month,
    COUNT(f.transaction_id) as transaction_count
FROM warehouse.fact_transactions f
JOIN warehouse.dim_date d ON f.date_id = d.date_id
GROUP BY f.customer_id, d.year, d.month
HAVING COUNT(f.transaction_id) > 50
ORDER BY transaction_count DESC;

-- 9. Suspicious activity detection rules (e.g., Multiple large transactions in a single day)
SELECT 
    f.customer_id, 
    d.full_date,
    COUNT(f.transaction_id) as large_tx_count,
    SUM(f.amount) as total_large_amount
FROM warehouse.fact_transactions f
JOIN warehouse.dim_date d ON f.date_id = d.date_id
WHERE f.amount > 4000 -- Threshold for large transaction
GROUP BY f.customer_id, d.full_date
HAVING COUNT(f.transaction_id) >= 3
ORDER BY large_tx_count DESC;
