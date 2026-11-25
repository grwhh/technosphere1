CREATE OR REPLACE VIEW v_catalog AS
SELECT
    pi.id AS product_item_id,
    pm.id AS model_id,
    pm.category,
    pm.subcategory,
    pm.name AS model_name,
    pm.manufacturer,
    pm.image_url,
    pm.description,
    pm.specs,
    pm.price,
    m.id AS modification_id,
    m.value AS modification_value,
    pi.quantity_available
FROM product_items pi
JOIN product_models pm ON pm.id = pi.model_id
JOIN modifications m ON m.id = pi.modification_id;

CREATE OR REPLACE VIEW v_catalog_public AS
SELECT *
FROM v_catalog
WHERE quantity_available > 0;

CREATE OR REPLACE VIEW v_order_totals AS
SELECT
    o.id,
    o.order_number,
    o.order_date,
    o.customer_full_name,
    o.customer_phone,
    o.status,
    COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS total_amount
FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id, o.order_number, o.order_date, o.customer_full_name, o.customer_phone, o.status;

CREATE OR REPLACE VIEW v_order_details AS
SELECT
    o.order_number,
    o.order_date,
    o.customer_full_name,
    pm.name AS model_name,
    m.value AS modification_value,
    oi.quantity,
    oi.unit_price,
    (oi.quantity * oi.unit_price) AS line_total
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN product_items pi ON pi.id = oi.product_item_id
JOIN product_models pm ON pm.id = pi.model_id
JOIN modifications m ON m.id = pi.modification_id;


CREATE OR REPLACE FUNCTION authenticate(p_login TEXT)
RETURNS TABLE (
    user_id INTEGER,
    full_name TEXT,
    user_role VARCHAR(20)
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        u.id,
        (u.last_name || ' ' || u.first_name || COALESCE(' ' || u.middle_name, ''))::TEXT,
        u.role
    FROM users u
    WHERE u.login = p_login
      AND u.is_active = TRUE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Пользователь с логином % не найден или неактивен', p_login;
    END IF;
END;
$$ LANGUAGE plpgsql STABLE;