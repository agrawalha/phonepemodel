-- Example analysis queries for PhonePe Transaction Insights

-- 1) Total transaction amount by category (India overall)
SELECT category, SUM(txn_amount) AS total_amount, SUM(txn_count) AS total_count
FROM Aggregated_transaction
GROUP BY category
ORDER BY total_amount DESC;

-- 2) Top 10 states by transaction amount
SELECT state, SUM(txn_amount) AS total_amount, SUM(txn_count) AS total_count
FROM Aggregated_transaction
GROUP BY state
ORDER BY total_amount DESC
LIMIT 10;

-- 3) Trend over time (India)
SELECT year, quarter,
       SUM(txn_amount) AS total_amount,
       SUM(txn_count) AS total_count
FROM Aggregated_transaction
GROUP BY year, quarter
ORDER BY year, quarter;

-- 4) District totals by state-quarter (map)
SELECT state, year, quarter, district,
       SUM(txn_amount) AS total_amount,
       SUM(txn_count) AS total_count
FROM Map_map
GROUP BY state, year, quarter, district
ORDER BY total_amount DESC;

-- 5) Top pincodes overall (Top_map)
SELECT entity AS pincode,
       SUM(txn_amount) AS total_amount,
       SUM(txn_count) AS total_count
FROM Top_map
WHERE level = 'pincode'
GROUP BY entity
ORDER BY total_amount DESC
LIMIT 15;

-- 6) Insurance trend (India)
SELECT year, quarter,
       SUM(ins_amount) AS total_amount,
       SUM(ins_count) AS total_count
FROM Aggregated_insurance
GROUP BY year, quarter
ORDER BY year, quarter;

-- 7) User engagement by device brand (Aggregated_user)
SELECT brand, SUM(user_count) AS users
FROM Aggregated_user
WHERE brand IS NOT NULL
GROUP BY brand
ORDER BY users DESC;

