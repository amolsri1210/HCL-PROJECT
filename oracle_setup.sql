-- Oracle SQL Schema Setup for Bank Customer Churn Analysis

CREATE TABLE dim_geographies (
    geography    VARCHAR2(30) PRIMARY KEY,
    country_code VARCHAR2(4) NOT NULL,
    market_tier  VARCHAR2(20) NOT NULL
);

CREATE TABLE dim_product_tiers (
    num_of_products  NUMBER(2) PRIMARY KEY,
    product_bundle   VARCHAR2(30) NOT NULL,
    cross_sell_level VARCHAR2(20) NOT NULL
);

CREATE TABLE customers (
    customer_id      NUMBER PRIMARY KEY,
    credit_score     NUMBER(3) NOT NULL,
    geography        VARCHAR2(30) NOT NULL REFERENCES dim_geographies(geography),
    gender           VARCHAR2(10) NOT NULL,
    age              NUMBER(3) NOT NULL CHECK (age BETWEEN 18 AND 95),
    tenure           NUMBER(2) NOT NULL,
    balance          NUMBER(12, 2) NOT NULL CHECK (balance >= 0),
    num_of_products  NUMBER(2) NOT NULL REFERENCES dim_product_tiers(num_of_products),
    has_cr_card      NUMBER(1) NOT NULL CHECK (has_cr_card IN (0, 1)),
    is_active_member NUMBER(1) NOT NULL CHECK (is_active_member IN (0, 1)),
    estimated_salary NUMBER(12, 2) NOT NULL,
    exited           NUMBER(1) NOT NULL CHECK (exited IN (0, 1))
);

CREATE TABLE quarantined_customers (
    customer_id     NUMBER PRIMARY KEY,
    raw_geography   VARCHAR2(40),
    gender          VARCHAR2(10),
    age             NUMBER(4),
    balance         NUMBER(14, 2),
    num_of_products NUMBER(2),
    exited          NUMBER(1),
    issue_reason    VARCHAR2(50) NOT NULL
);
