
SELECT product_item_id, category, model_name, manufacturer, price,
       modification_value, quantity_available
FROM v_catalog_public
ORDER BY model_name;


SELECT *
FROM v_catalog_public
WHERE category = 'Ноутбуки'
  AND (model_name ILIKE '%Lenovo%' OR manufacturer ILIKE '%Lenovo%')
ORDER BY price ASC;


SELECT * FROM authenticate('manager1');


SELECT order_number, order_date, customer_full_name, status, total_amount
FROM v_order_totals
ORDER BY order_date DESC;

SELECT *
FROM v_order_details
WHERE order_number = 'ORD-001';


WITH new_order AS (
    INSERT INTO orders
    (order_number, order_date, customer_full_name, customer_phone, created_by_user_id)
    VALUES
    ('ORD-006', CURRENT_DATE, 'Новый Клиент', '+7-900-000-00-00', 4)
    RETURNING id
)
INSERT INTO order_items (order_id, product_item_id, quantity, unit_price)
SELECT id, 1, 1, (SELECT price FROM product_models WHERE id = 1)
FROM new_order;


UPDATE order_items
SET quantity = 2
WHERE order_id = 6
  AND product_item_id = 1;


DELETE FROM order_items
WHERE order_id = 6
  AND product_item_id = 1;


DELETE FROM orders
WHERE order_number = 'ORD-006';


UPDATE orders
SET order_date = '2026-02-15'
WHERE order_number = 'ORD-002';