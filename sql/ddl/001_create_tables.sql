
-- ============================================
-- Retail Analytics Pipeline
-- Initial database schema
-- ============================================

-- 1. Stores
CREATE TABLE stores (
    store_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    store_code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    timezone VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- 2. Products
CREATE TABLE products (
    product_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sku VARCHAR(100) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- 3. Sales
CREATE TABLE sales (
    sale_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    store_id BIGINT NOT NULL,
    external_sale_id VARCHAR(100) NOT NULL,
    source_system VARCHAR(50) NOT NULL,
    sold_at TIMESTAMPTZ NOT NULL,
    currency CHAR(3) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_sales_store
        FOREIGN KEY (store_id)
        REFERENCES stores(store_id),

    CONSTRAINT uq_sales_external_id
        UNIQUE (store_id, source_system, external_sale_id)
);


-- 4. Sale items
CREATE TABLE sale_items (
    sale_item_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sale_id BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    line_number INTEGER NOT NULL,
    quantity NUMERIC(12, 3) NOT NULL,
    unit_price NUMERIC(12, 2) NOT NULL,
    discount_amount NUMERIC(12, 2) NOT NULL DEFAULT 0,

    CONSTRAINT fk_sale_items_sale
        FOREIGN KEY (sale_id)
        REFERENCES sales(sale_id),

    CONSTRAINT fk_sale_items_product
        FOREIGN KEY (product_id)
        REFERENCES products(product_id),

    CONSTRAINT uq_sale_item_line
        UNIQUE (sale_id, line_number),

    CONSTRAINT chk_quantity_positive
        CHECK (quantity > 0),

    CONSTRAINT chk_unit_price_nonnegative
        CHECK (unit_price >= 0),

    CONSTRAINT chk_discount_nonnegative
        CHECK (discount_amount >= 0),

    CONSTRAINT chk_discount_not_exceeding_total
        CHECK (discount_amount <= quantity * unit_price)
);


-- ============================================
-- Indexes
-- ============================================

CREATE INDEX idx_sales_store_sold_at
    ON sales(store_id, sold_at);

CREATE INDEX idx_sale_items_product_id
    ON sale_items(product_id);

CREATE INDEX idx_sale_items_sale_id
    ON sale_items(sale_id);
