-- PhonePe Pulse-style schema (SQLite/Postgres compatible)

-- Aggregated Tables
CREATE TABLE IF NOT EXISTS Aggregated_user (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  state TEXT,
  year INTEGER NOT NULL,
  quarter INTEGER NOT NULL,
  brand TEXT,
  user_count INTEGER,
  user_percentage REAL
);

CREATE TABLE IF NOT EXISTS Aggregated_transaction (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  state TEXT,
  year INTEGER NOT NULL,
  quarter INTEGER NOT NULL,
  category TEXT,
  txn_count INTEGER,
  txn_amount REAL
);

CREATE TABLE IF NOT EXISTS Aggregated_insurance (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  state TEXT,
  year INTEGER NOT NULL,
  quarter INTEGER NOT NULL,
  category TEXT,
  ins_count INTEGER,
  ins_amount REAL
);

-- Map Tables
CREATE TABLE IF NOT EXISTS Map_user (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  state TEXT,
  year INTEGER NOT NULL,
  quarter INTEGER NOT NULL,
  district TEXT,
  registered_users INTEGER,
  app_opens INTEGER
);

CREATE TABLE IF NOT EXISTS Map_map (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  state TEXT,
  year INTEGER NOT NULL,
  quarter INTEGER NOT NULL,
  district TEXT,
  txn_count INTEGER,
  txn_amount REAL
);

CREATE TABLE IF NOT EXISTS Map_insurance (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  state TEXT,
  year INTEGER NOT NULL,
  quarter INTEGER NOT NULL,
  district TEXT,
  ins_count INTEGER,
  ins_amount REAL
);

-- Top Tables
CREATE TABLE IF NOT EXISTS Top_user (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  state TEXT,
  year INTEGER NOT NULL,
  quarter INTEGER NOT NULL,
  level TEXT NOT NULL, -- district|pincode
  entity TEXT NOT NULL,
  registered_users INTEGER
);

CREATE TABLE IF NOT EXISTS Top_map (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  state TEXT,
  year INTEGER NOT NULL,
  quarter INTEGER NOT NULL,
  level TEXT NOT NULL, -- district|pincode
  entity TEXT NOT NULL,
  txn_count INTEGER,
  txn_amount REAL
);

CREATE TABLE IF NOT EXISTS Top_insurance (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  state TEXT,
  year INTEGER NOT NULL,
  quarter INTEGER NOT NULL,
  level TEXT NOT NULL, -- district|pincode
  entity TEXT NOT NULL,
  ins_count INTEGER,
  ins_amount REAL
);

-- Helpful indexes
CREATE INDEX IF NOT EXISTS idx_agg_txn_state_yq ON Aggregated_transaction(state, year, quarter);
CREATE INDEX IF NOT EXISTS idx_agg_user_state_yq ON Aggregated_user(state, year, quarter);
CREATE INDEX IF NOT EXISTS idx_agg_ins_state_yq ON Aggregated_insurance(state, year, quarter);
CREATE INDEX IF NOT EXISTS idx_map_map_state_yq ON Map_map(state, year, quarter);
CREATE INDEX IF NOT EXISTS idx_top_map_state_yq ON Top_map(state, year, quarter);
