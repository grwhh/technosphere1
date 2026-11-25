DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS product_items CASCADE;
DROP TABLE IF EXISTS modifications CASCADE;
DROP TABLE IF EXISTS product_models CASCADE;
DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE users (
    id          SERIAL PRIMARY KEY,
    last_name   VARCHAR(100) NOT NULL,
    first_name  VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    login       VARCHAR(50) NOT NULL UNIQUE,
    role        VARCHAR(20) NOT NULL
                CHECK (role IN ('admin', 'manager', 'user')),
    is_active   BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE product_models (
    id           SERIAL PRIMARY KEY,
    category     VARCHAR(100) NOT NULL,
    subcategory  VARCHAR(100),
    name         VARCHAR(200) NOT NULL,
    manufacturer VARCHAR(100) NOT NULL,
    image_url    TEXT NOT NULL,
    description  TEXT,
    specs        JSONB NOT NULL DEFAULT '{}'::jsonb,
    price        NUMERIC(12, 2) NOT NULL CHECK (price >= 0)
);

CREATE TABLE modifications (
    id    SERIAL PRIMARY KEY,
    value VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE product_items (
    id                 SERIAL PRIMARY KEY,
    model_id           INTEGER NOT NULL REFERENCES product_models(id) ON DELETE CASCADE,
    modification_id    INTEGER NOT NULL REFERENCES modifications(id) ON DELETE RESTRICT,
    quantity_available INTEGER NOT NULL DEFAULT 0 CHECK (quantity_available >= 0),
    UNIQUE (model_id, modification_id)
);

CREATE TABLE orders (
    id                 SERIAL PRIMARY KEY,
    order_number       VARCHAR(20) NOT NULL UNIQUE,
    order_date         DATE NOT NULL DEFAULT CURRENT_DATE,
    customer_full_name VARCHAR(200) NOT NULL,
    customer_phone     VARCHAR(30),
    status             VARCHAR(20) NOT NULL DEFAULT 'new'
                       CHECK (status IN ('new', 'processing', 'completed', 'cancelled')),
    created_by_user_id INTEGER REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE order_items (
    id              SERIAL PRIMARY KEY,
    order_id        INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_item_id INTEGER NOT NULL REFERENCES product_items(id) ON DELETE RESTRICT,
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    unit_price      NUMERIC(12, 2) NOT NULL CHECK (unit_price >= 0),
    UNIQUE (order_id, product_item_id)
);