
INSERT INTO users (last_name, first_name, middle_name, login, role) VALUES
('Администратов', 'Алексей', 'Викторович', 'admin',    'admin'),
('Менеджеров',    'Иван',    'Сергеевич',  'manager1', 'manager'),
('Менеджерова',   'Ольга',   'Петровна',   'manager2', 'manager'),
('Пользователев', 'Дмитрий', 'Андреевич',  'user1',    'user'),
('Клиентова',     'Анна',    'Игоревна',   'user2',    'user');


INSERT INTO product_models
(category, subcategory, name, manufacturer, image_url, description, specs, price) VALUES
('Ноутбуки', 'Домашние', 'Lenovo IdeaPad 3 15IAU7', 'Lenovo',
 'https://placehold.co/600x400?text=Lenovo+IdeaPad+3',
 'Ноутбук для учёбы и офисных задач',
 '{"CPU":"Intel Core i5-1235U","RAM":"16 ГБ","SSD":"512 ГБ"}'::jsonb,
 62990.00),

('Ноутбуки', 'Игровые', 'ASUS TUF Gaming F15', 'ASUS',
 'https://placehold.co/600x400?text=ASUS+TUF+F15',
 'Игровой ноутбук с дискретной видеокартой',
 '{"CPU":"Intel Core i7-12700H","RAM":"32 ГБ","GPU":"RTX 4060","SSD":"1 ТБ"}'::jsonb,
 89990.00),

('Видеокарты', 'Игровые', 'Palit NVIDIA GeForce RTX 4060', 'Palit',
 'https://placehold.co/600x400?text=RTX+4060',
 'Видеокарта для игр и работы с графикой',
 '{"GPU":"RTX 4060","VRAM":"8 ГБ GDDR6","Interface":"PCIe 4.0"}'::jsonb,
 34990.00),

('Комплектующие', 'Накопители', 'Samsung 980 SSD', 'Samsung',
 'https://placehold.co/600x400?text=Samsung+980',
 'Быстрый NVMe SSD для системы и данных',
 '{"Type":"NVMe M.2","Capacity":"1 ТБ","Read":"3500 МБ/с"}'::jsonb,
 7490.00),

('Периферия', 'Мониторы', 'Dell UltraSharp U2422H', 'Dell',
 'https://placehold.co/600x400?text=Dell+U2422H',
 '24-дюймовый монитор для офиса',
 '{"Diagonal":"24 дюйма","Resolution":"1920x1200","Panel":"IPS"}'::jsonb,
 15990.00);


INSERT INTO modifications (value) VALUES
('16 ГБ ОЗУ'),
('32 ГБ ОЗУ'),
('8 ГБ GDDR6'),
('1 ТБ SSD'),
('24 дюйма, чёрный');


INSERT INTO product_items (model_id, modification_id, quantity_available) VALUES
(1, 1, 10),
(2, 2, 5),
(3, 3, 7),
(4, 4, 20),
(5, 5, 3);


INSERT INTO orders
(order_number, order_date, customer_full_name, customer_phone, status, created_by_user_id) VALUES
('ORD-001', '2026-02-10', 'Иванов Иван Иванович',       '+7-900-100-01-01', 'completed',  2),
('ORD-002', '2026-02-11', 'Петрова Анна Сергеевна',    '+7-900-100-02-02', 'new',        3),
('ORD-003', '2026-02-12', 'Сидоров Пётр Алексеевич',   '+7-900-100-03-03', 'processing', 2),
('ORD-004', '2026-02-13', 'Кузнецова Мария Викторовна','+7-900-100-04-04', 'new',        3),
('ORD-005', '2026-02-14', 'Смирнов Алексей Николаевич','+7-900-100-05-05', 'cancelled',  1);


INSERT INTO order_items (order_id, product_item_id, quantity, unit_price) VALUES
(1, 1, 1, 62990.00),
(1, 4, 2,  7490.00),
(2, 2, 1, 89990.00),
(3, 3, 1, 34990.00),
(4, 5, 1, 15990.00);