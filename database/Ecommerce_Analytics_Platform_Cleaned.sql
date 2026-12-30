/*
    E-COMMERCE ANALYTICS PLATFORM
    Microsoft SQL Server
    Cleaned, consolidated setup and sample-data script

    Safety notes:
    - No DROP TABLE, DELETE, or TRUNCATE statements are used.
    - Existing rows are not deleted or overwritten.
    - Table creation is guarded so existing tables are preserved.
    - Seed customers/products are inserted only when their natural key is absent.
    - Generated orders are added only to bring each generated customer up to
      two orders; rerunning this section does not intentionally duplicate them.
    - Run this script against a development database first and take a backup
      before applying schema changes to any important database.
*/

SET NOCOUNT ON;
SET XACT_ABORT ON;
GO

/* ============================================================
   1. CREATE AND SELECT DATABASE
   ============================================================ */

IF DB_ID(N'ecommerce_analytics') IS NULL
BEGIN
    EXEC(N'CREATE DATABASE ecommerce_analytics;');
    PRINT 'Database ecommerce_analytics created.';
END
ELSE
BEGIN
    PRINT 'Database ecommerce_analytics already exists; keeping it.';
END;
GO

USE ecommerce_analytics;
GO

/* ============================================================
   2. CREATE TABLES
   Stored procedures are retained, and each procedure is safe
   to execute again when its table already exists.
   ============================================================ */

CREATE OR ALTER PROCEDURE dbo.sp_create_customers
AS
BEGIN
    SET NOCOUNT ON;

    IF OBJECT_ID(N'dbo.customers', N'U') IS NULL
    BEGIN
        CREATE TABLE dbo.customers
        (
            customer_id INT IDENTITY(1,1) PRIMARY KEY,
            customer_name VARCHAR(100) NOT NULL,
            email VARCHAR(150) NULL UNIQUE,
            phone VARCHAR(20) NULL,
            city VARCHAR(100) NULL,
            state VARCHAR(100) NULL,
            region VARCHAR(50) NULL,
            registration_date DATETIME2 NOT NULL
                CONSTRAINT DF_customers_registration_date DEFAULT SYSDATETIME()
        );
        PRINT 'Created dbo.customers.';
    END
    ELSE
        PRINT 'dbo.customers already exists; no changes made.';
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_create_products
AS
BEGIN
    SET NOCOUNT ON;

    IF OBJECT_ID(N'dbo.products', N'U') IS NULL
    BEGIN
        CREATE TABLE dbo.products
        (
            product_id INT IDENTITY(1,1) PRIMARY KEY,
            product_name VARCHAR(150) NOT NULL,
            category VARCHAR(100) NULL,
            selling_price DECIMAL(12,2) NOT NULL
                CHECK (selling_price >= 0),
            cost_price DECIMAL(12,2) NOT NULL
                CHECK (cost_price >= 0),
            stock_quantity INT NOT NULL
                CONSTRAINT DF_products_stock_quantity DEFAULT 0
                CHECK (stock_quantity >= 0)
        );
        PRINT 'Created dbo.products.';
    END
    ELSE
        PRINT 'dbo.products already exists; no changes made.';
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_create_orders
AS
BEGIN
    SET NOCOUNT ON;

    IF OBJECT_ID(N'dbo.orders', N'U') IS NULL
    BEGIN
        CREATE TABLE dbo.orders
        (
            order_id INT IDENTITY(1,1) PRIMARY KEY,
            customer_id INT NOT NULL,
            order_date DATETIME2 NOT NULL
                CONSTRAINT DF_orders_order_date DEFAULT SYSDATETIME(),
            payment_method VARCHAR(50) NULL,
            order_status VARCHAR(30) NOT NULL
                CONSTRAINT DF_orders_order_status DEFAULT 'Pending',
            shipping_region VARCHAR(50) NULL,

            CONSTRAINT FK_orders_customers
                FOREIGN KEY (customer_id)
                REFERENCES dbo.customers(customer_id)
        );
        PRINT 'Created dbo.orders.';
    END
    ELSE
        PRINT 'dbo.orders already exists; no changes made.';
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_create_order_items
AS
BEGIN
    SET NOCOUNT ON;

    IF OBJECT_ID(N'dbo.order_items', N'U') IS NULL
    BEGIN
        CREATE TABLE dbo.order_items
        (
            order_item_id INT IDENTITY(1,1) PRIMARY KEY,
            order_id INT NOT NULL,
            product_id INT NOT NULL,
            quantity INT NOT NULL CHECK (quantity > 0),
            unit_price DECIMAL(12,2) NOT NULL CHECK (unit_price >= 0),
            discount DECIMAL(12,2) NOT NULL
                CONSTRAINT DF_order_items_discount DEFAULT 0
                CHECK (discount >= 0),

            CONSTRAINT FK_order_items_orders
                FOREIGN KEY (order_id)
                REFERENCES dbo.orders(order_id),

            CONSTRAINT FK_order_items_products
                FOREIGN KEY (product_id)
                REFERENCES dbo.products(product_id)
        );
        PRINT 'Created dbo.order_items.';
    END
    ELSE
        PRINT 'dbo.order_items already exists; no changes made.';
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_create_payments
AS
BEGIN
    SET NOCOUNT ON;

    IF OBJECT_ID(N'dbo.payments', N'U') IS NULL
    BEGIN
        CREATE TABLE dbo.payments
        (
            payment_id INT IDENTITY(1,1) PRIMARY KEY,
            order_id INT NOT NULL,
            payment_date DATETIME2 NOT NULL
                CONSTRAINT DF_payments_payment_date DEFAULT SYSDATETIME(),
            payment_method VARCHAR(50) NOT NULL,
            amount DECIMAL(12,2) NOT NULL CHECK (amount >= 0),
            payment_status VARCHAR(30) NOT NULL
                CONSTRAINT DF_payments_payment_status DEFAULT 'Pending',

            CONSTRAINT FK_payments_orders
                FOREIGN KEY (order_id)
                REFERENCES dbo.orders(order_id)
        );
        PRINT 'Created dbo.payments.';
    END
    ELSE
        PRINT 'dbo.payments already exists; no changes made.';
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_create_shipments
AS
BEGIN
    SET NOCOUNT ON;

    IF OBJECT_ID(N'dbo.shipments', N'U') IS NULL
    BEGIN
        CREATE TABLE dbo.shipments
        (
            shipment_id INT IDENTITY(1,1) PRIMARY KEY,
            order_id INT NOT NULL,
            courier_name VARCHAR(100) NULL,
            tracking_number VARCHAR(100) NULL UNIQUE,
            shipping_date DATETIME2 NULL,
            expected_delivery_date DATETIME2 NULL,
            actual_delivery_date DATETIME2 NULL,
            shipping_status VARCHAR(30) NOT NULL
                CONSTRAINT DF_shipments_shipping_status DEFAULT 'Processing',

            CONSTRAINT FK_shipments_orders
                FOREIGN KEY (order_id)
                REFERENCES dbo.orders(order_id)
        );
        PRINT 'Created dbo.shipments.';
    END
    ELSE
        PRINT 'dbo.shipments already exists; no changes made.';
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_create_returns
AS
BEGIN
    SET NOCOUNT ON;

    IF OBJECT_ID(N'dbo.returns', N'U') IS NULL
    BEGIN
        CREATE TABLE dbo.returns
        (
            return_id INT IDENTITY(1,1) PRIMARY KEY,
            order_item_id INT NOT NULL,
            return_date DATETIME2 NOT NULL
                CONSTRAINT DF_returns_return_date DEFAULT SYSDATETIME(),
            return_quantity INT NOT NULL CHECK (return_quantity > 0),
            return_reason VARCHAR(200) NULL,
            refund_amount DECIMAL(12,2) NOT NULL
                CONSTRAINT DF_returns_refund_amount DEFAULT 0
                CHECK (refund_amount >= 0),
            return_status VARCHAR(30) NOT NULL
                CONSTRAINT DF_returns_return_status DEFAULT 'Requested',

            CONSTRAINT FK_returns_order_items
                FOREIGN KEY (order_item_id)
                REFERENCES dbo.order_items(order_item_id)
        );
        PRINT 'Created dbo.returns.';
    END
    ELSE
        PRINT 'dbo.returns already exists; no changes made.';
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_create_inventory
AS
BEGIN
    SET NOCOUNT ON;

    IF OBJECT_ID(N'dbo.inventory', N'U') IS NULL
    BEGIN
        CREATE TABLE dbo.inventory
        (
            inventory_id INT IDENTITY(1,1) PRIMARY KEY,
            product_id INT NOT NULL,
            transaction_date DATETIME2 NOT NULL
                CONSTRAINT DF_inventory_transaction_date DEFAULT SYSDATETIME(),
            transaction_type VARCHAR(30) NOT NULL,
            quantity_changed INT NOT NULL CHECK (quantity_changed > 0),
            remarks VARCHAR(200) NULL,

            CONSTRAINT FK_inventory_products
                FOREIGN KEY (product_id)
                REFERENCES dbo.products(product_id),

            CONSTRAINT CK_inventory_transaction_type
                CHECK (transaction_type IN
                    ('Stock In', 'Sale', 'Return', 'Damaged', 'Adjustment'))
        );
        PRINT 'Created dbo.inventory.';
    END
    ELSE
        PRINT 'dbo.inventory already exists; no changes made.';
END;
GO

/* Execute the table-creation procedures in foreign-key order. */
EXEC dbo.sp_create_customers;
GO
EXEC dbo.sp_create_products;
GO
EXEC dbo.sp_create_orders;
GO
EXEC dbo.sp_create_order_items;
GO
EXEC dbo.sp_create_payments;
GO
EXEC dbo.sp_create_shipments;
GO
EXEC dbo.sp_create_returns;
GO
EXEC dbo.sp_create_inventory;
GO

/* ============================================================
   3. INSERT BASE SAMPLE CUSTOMERS AND PRODUCTS
   Natural-key checks prevent duplicate seed rows on reruns.
   Existing records are not updated or removed.
   ============================================================ */

USE ecommerce_analytics;
GO

INSERT INTO dbo.customers
    (customer_name, email, phone, city, state, region)
SELECT v.customer_name, v.email, v.phone, v.city, v.state, v.region
FROM (VALUES
    ('Rahul Sharma', 'rahul@gmail.com', '9876543210', 'Hyderabad', 'Telangana', 'South'),
    ('Priya Reddy', 'priya@gmail.com', '9876543211', 'Bangalore', 'Karnataka', 'South'),
    ('Arjun Kumar', 'arjun@gmail.com', '9876543212', 'Mumbai', 'Maharashtra', 'West'),
    ('Sneha Patel', 'sneha@gmail.com', '9876543213', 'Ahmedabad', 'Gujarat', 'West')
) AS v(customer_name, email, phone, city, state, region)
WHERE NOT EXISTS
(
    SELECT 1
    FROM dbo.customers AS c
    WHERE c.email = v.email
);
GO

INSERT INTO dbo.products
    (product_name, category, selling_price, cost_price, stock_quantity)
SELECT v.product_name, v.category, v.selling_price, v.cost_price, v.stock_quantity
FROM (VALUES
    ('Samsung Galaxy S24', 'Electronics', CAST(74999.00 AS DECIMAL(12,2)), CAST(62000.00 AS DECIMAL(12,2)), 50),
    ('iPhone 15', 'Electronics', CAST(69999.00 AS DECIMAL(12,2)), CAST(58000.00 AS DECIMAL(12,2)), 35),
    ('HP Laptop 15', 'Computers', CAST(55999.00 AS DECIMAL(12,2)), CAST(45000.00 AS DECIMAL(12,2)), 25),
    ('Wildcraft Backpack', 'Accessories', CAST(1999.00 AS DECIMAL(12,2)), CAST(1200.00 AS DECIMAL(12,2)), 45)
) AS v(product_name, category, selling_price, cost_price, stock_quantity)
WHERE NOT EXISTS
(
    SELECT 1
    FROM dbo.products AS p
    WHERE p.product_name = v.product_name
);
GO

/* ============================================================
   4. GENERATE ADDITIONAL SAMPLE DATA
   - Adds the ten named customers only if their email is absent.
   - Creates up to two orders per generated customer.
   - Uses actual identity values; does not assume fixed IDs.
   - Inserts child records only for orders created in this run.
   - Entire data-generation operation is transactional.
   ============================================================ */

USE ecommerce_analytics;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;

    /* 4.1 Add the additional customers if they do not exist. */
    INSERT INTO dbo.customers
        (customer_name, email, phone, city, state, region)
    SELECT v.customer_name, v.email, v.phone, v.city, v.state, v.region
    FROM (VALUES
        ('Amit Verma', 'amit@gmail.com', '9000000001', 'Delhi', 'Delhi', 'North'),
        ('Kavya Nair', 'kavya@gmail.com', '9000000002', 'Kochi', 'Kerala', 'South'),
        ('Rohan Mehta', 'rohan@gmail.com', '9000000003', 'Pune', 'Maharashtra', 'West'),
        ('Ananya Das', 'ananya@gmail.com', '9000000004', 'Kolkata', 'West Bengal', 'East'),
        ('Vikram Singh', 'vikram@gmail.com', '9000000005', 'Jaipur', 'Rajasthan', 'North'),
        ('Meera Iyer', 'meera@gmail.com', '9000000006', 'Chennai', 'Tamil Nadu', 'South'),
        ('Karan Shah', 'karan@gmail.com', '9000000007', 'Surat', 'Gujarat', 'West'),
        ('Divya Rao', 'divya@gmail.com', '9000000008', 'Visakhapatnam', 'Andhra Pradesh', 'South'),
        ('Aditya Roy', 'aditya@gmail.com', '9000000009', 'Bhubaneswar', 'Odisha', 'East'),
        ('Neha Gupta', 'neha@gmail.com', '9000000010', 'Lucknow', 'Uttar Pradesh', 'North')
    ) AS v(customer_name, email, phone, city, state, region)
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM dbo.customers AS c
        WHERE c.email = v.email
    );

    /* Map the ten generated customers to stable sequence numbers. */
    DECLARE @CustomerMap TABLE
    (
        customer_id INT PRIMARY KEY,
        customer_no INT NOT NULL
    );

    INSERT INTO @CustomerMap (customer_id, customer_no)
    SELECT
        c.customer_id,
        ROW_NUMBER() OVER (ORDER BY v.customer_no)
    FROM (VALUES
        ('amit@gmail.com', 1),
        ('kavya@gmail.com', 2),
        ('rohan@gmail.com', 3),
        ('ananya@gmail.com', 4),
        ('vikram@gmail.com', 5),
        ('meera@gmail.com', 6),
        ('karan@gmail.com', 7),
        ('divya@gmail.com', 8),
        ('aditya@gmail.com', 9),
        ('neha@gmail.com', 10)
    ) AS v(email, customer_no)
    INNER JOIN dbo.customers AS c
        ON c.email = v.email;

    /* Build a map of available products. */
    DECLARE @ProductMap TABLE
    (
        product_id INT PRIMARY KEY,
        product_no INT NOT NULL
    );

    INSERT INTO @ProductMap (product_id, product_no)
    SELECT
        product_id,
        ROW_NUMBER() OVER (ORDER BY product_id)
    FROM dbo.products;

    DECLARE @ProductCount INT = (SELECT COUNT(*) FROM @ProductMap);

    IF @ProductCount < 2
        THROW 50001, 'At least two products are required before generating orders.', 1;

    /* Select only order slots that are still missing for each
       generated customer. The unique customer/date/slot logic
       prevents this sample-generation section from duplicating
       its own orders when rerun. */
    DECLARE @OrderSeed TABLE
    (
        customer_id INT NOT NULL,
        customer_no INT NOT NULL,
        order_slot INT NOT NULL,
        order_date DATETIME2 NOT NULL,
        order_status VARCHAR(30) NOT NULL,
        payment_method VARCHAR(50) NOT NULL,
        shipping_region VARCHAR(50) NULL,
        PRIMARY KEY (customer_id, order_slot)
    );

    INSERT INTO @OrderSeed
        (customer_id, customer_no, order_slot, order_date,
         order_status, payment_method, shipping_region)
    SELECT
        cm.customer_id,
        cm.customer_no,
        s.order_slot,
        DATEADD
        (
            DAY,
            (cm.customer_no - 1) * 3 + s.order_slot,
            CAST('2026-02-01T10:00:00' AS DATETIME2)
        ),
        CASE (cm.customer_no + s.order_slot) % 5
            WHEN 0 THEN 'Pending'
            WHEN 1 THEN 'Processing'
            WHEN 2 THEN 'Shipped'
            ELSE 'Delivered'
        END,
        CASE cm.customer_no % 3
            WHEN 0 THEN 'UPI'
            WHEN 1 THEN 'Credit Card'
            ELSE 'Debit Card'
        END,
        c.region
    FROM @CustomerMap AS cm
    INNER JOIN dbo.customers AS c
        ON c.customer_id = cm.customer_id
    CROSS JOIN (VALUES (1), (2)) AS s(order_slot)
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM dbo.orders AS existing_order
        WHERE existing_order.customer_id = cm.customer_id
          AND existing_order.order_date = DATEADD
          (
              DAY,
              (cm.customer_no - 1) * 3 + s.order_slot,
              CAST('2026-02-01T10:00:00' AS DATETIME2)
          )
    );

    CREATE TABLE #NewOrders
    (
        order_id INT NOT NULL PRIMARY KEY,
        customer_id INT NOT NULL,
        order_status VARCHAR(30) NOT NULL,
        order_date DATETIME2 NOT NULL,
        payment_method VARCHAR(50) NOT NULL,
        shipping_region VARCHAR(50) NULL,
        customer_no INT NULL
    );

    INSERT INTO dbo.orders
        (customer_id, order_date, payment_method, order_status, shipping_region)
    OUTPUT
        inserted.order_id,
        inserted.customer_id,
        inserted.order_status,
        inserted.order_date,
        inserted.payment_method,
        inserted.shipping_region
    INTO #NewOrders
        (order_id, customer_id, order_status, order_date,
         payment_method, shipping_region)
    SELECT
        seed.customer_id,
        seed.order_date,
        seed.payment_method,
        seed.order_status,
        seed.shipping_region
    FROM @OrderSeed AS seed;

    /* Add the sample-customer sequence after the INSERT OUTPUT. */
    UPDATE new_order
    SET customer_no = customer_map.customer_no
    FROM #NewOrders AS new_order
    INNER JOIN @CustomerMap AS customer_map
        ON customer_map.customer_id = new_order.customer_id;

    /* Create two order items for each order created in this run. */
    CREATE TABLE #NewOrderItems
    (
        order_item_id INT NOT NULL PRIMARY KEY,
        order_id INT NOT NULL,
        product_id INT NOT NULL,
        quantity INT NOT NULL,
        unit_price DECIMAL(12,2) NOT NULL,
        discount DECIMAL(12,2) NOT NULL
    );

    INSERT INTO dbo.order_items
        (order_id, product_id, quantity, unit_price, discount)
    OUTPUT
        inserted.order_item_id,
        inserted.order_id,
        inserted.product_id,
        inserted.quantity,
        inserted.unit_price,
        inserted.discount
    INTO #NewOrderItems
        (order_item_id, order_id, product_id, quantity, unit_price, discount)
    SELECT
        o.order_id,
        p.product_id,
        item.quantity,
        product.selling_price,
        item.discount
    FROM #NewOrders AS o
    CROSS APPLY
    (
        VALUES
        (
            ((o.customer_no - 1) % @ProductCount) + 1,
            1 + (o.customer_no % 2),
            CAST(300.00 AS DECIMAL(12,2))
        ),
        (
            (o.customer_no % @ProductCount) + 1,
            1,
            CAST(0.00 AS DECIMAL(12,2))
        )
    ) AS item(product_no, quantity, discount)
    INNER JOIN @ProductMap AS p
        ON p.product_no = item.product_no
    INNER JOIN dbo.products AS product
        ON product.product_id = p.product_id;

    /* Create payment rows for the new orders. */
    INSERT INTO dbo.payments
        (order_id, payment_date, payment_method, amount, payment_status)
    SELECT
        o.order_id,
        DATEADD(HOUR, 1, o.order_date),
        o.payment_method,
        SUM((i.quantity * i.unit_price) - i.discount),
        CASE
            WHEN o.order_id % 5 = 0 THEN 'Pending'
            ELSE 'Completed'
        END
    FROM #NewOrders AS o
    INNER JOIN #NewOrderItems AS i
        ON i.order_id = o.order_id
    GROUP BY
        o.order_id,
        o.order_date,
        o.payment_method;

    /* Create shipment rows for orders that are not pending. */
    INSERT INTO dbo.shipments
        (order_id, courier_name, tracking_number, shipping_date,
         expected_delivery_date, actual_delivery_date, shipping_status)
    SELECT
        o.order_id,
        CASE o.order_id % 3
            WHEN 0 THEN 'BlueDart'
            WHEN 1 THEN 'Delhivery'
            ELSE 'DTDC'
        END,
        CONCAT('TRK-', o.order_id),
        DATEADD(DAY, 1, o.order_date),
        DATEADD(DAY, 5, o.order_date),
        CASE
            WHEN o.order_status = 'Delivered'
                THEN DATEADD(DAY, 4, o.order_date)
            ELSE NULL
        END,
        CASE
            WHEN o.order_status = 'Delivered' THEN 'Delivered'
            WHEN o.order_status = 'Shipped' THEN 'Shipped'
            ELSE 'Processing'
        END
    FROM #NewOrders AS o
    WHERE o.order_status <> 'Pending';

    /* Add up to two return examples, only for delivered new orders.
       This does not alter or remove any existing return records. */
    INSERT INTO dbo.returns
        (order_item_id, return_date, return_quantity, return_reason,
         refund_amount, return_status)
    SELECT TOP (2)
        i.order_item_id,
        DATEADD(DAY, 7, o.order_date),
        1,
        'Customer requested product return',
        CAST(i.unit_price - (i.discount / i.quantity) AS DECIMAL(12,2)),
        'Approved'
    FROM #NewOrderItems AS i
    INNER JOIN #NewOrders AS o
        ON o.order_id = i.order_id
    WHERE o.order_status = 'Delivered'
    ORDER BY o.order_id, i.order_item_id;

    /* Record sales movements for the new order items. */
    INSERT INTO dbo.inventory
        (product_id, transaction_date, transaction_type, quantity_changed, remarks)
    SELECT
        i.product_id,
        o.order_date,
        'Sale',
        i.quantity,
        CONCAT('Order sale: ', o.order_id)
    FROM #NewOrderItems AS i
    INNER JOIN #NewOrders AS o
        ON o.order_id = i.order_id;

    /* Record inventory movements for returns created in this run. */
    INSERT INTO dbo.inventory
        (product_id, transaction_date, transaction_type, quantity_changed, remarks)
    SELECT
        i.product_id,
        r.return_date,
        'Return',
        r.return_quantity,
        CONCAT('Product return: ', i.order_item_id)
    FROM dbo.returns AS r
    INNER JOIN #NewOrderItems AS i
        ON i.order_item_id = r.order_item_id
    WHERE r.return_reason = 'Customer requested product return'
      AND r.return_status = 'Approved'
      AND NOT EXISTS
      (
          SELECT 1
          FROM dbo.inventory AS inv
          WHERE inv.transaction_type = 'Return'
            AND inv.remarks = CONCAT('Product return: ', i.order_item_id)
      );

    COMMIT TRANSACTION;

    PRINT 'Sample data generation completed. Existing records were retained.';

    SELECT COUNT(*) AS OrdersCreatedInThisRun FROM #NewOrders;
    SELECT COUNT(*) AS OrderItemsCreatedInThisRun FROM #NewOrderItems;
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;
GO

/* ============================================================
   5. OPTIONAL DATA-QUALITY CHECKS
   These are read-only checks, not temporary debugging queries.
   They do not modify any records.
   ============================================================ */

USE ecommerce_analytics;
GO

SELECT
    t.TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES AS t
WHERE t.TABLE_TYPE = 'BASE TABLE'
  AND t.TABLE_SCHEMA = 'dbo'
ORDER BY t.TABLE_NAME;
GO

SELECT
    'customers' AS table_name, COUNT_BIG(*) AS total_records FROM dbo.customers
UNION ALL
SELECT 'products', COUNT_BIG(*) FROM dbo.products
UNION ALL
SELECT 'orders', COUNT_BIG(*) FROM dbo.orders
UNION ALL
SELECT 'order_items', COUNT_BIG(*) FROM dbo.order_items
UNION ALL
SELECT 'payments', COUNT_BIG(*) FROM dbo.payments
UNION ALL
SELECT 'shipments', COUNT_BIG(*) FROM dbo.shipments
UNION ALL
SELECT 'returns', COUNT_BIG(*) FROM dbo.returns
UNION ALL
SELECT 'inventory', COUNT_BIG(*) FROM dbo.inventory;
GO

/* Check for orphaned relationships. Foreign keys should prevent these. */
SELECT
    o.order_id
FROM dbo.orders AS o
LEFT JOIN dbo.customers AS c
    ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL;
GO

SELECT
    oi.order_item_id
FROM dbo.order_items AS oi
LEFT JOIN dbo.orders AS o
    ON o.order_id = oi.order_id
LEFT JOIN dbo.products AS p
    ON p.product_id = oi.product_id
WHERE o.order_id IS NULL
   OR p.product_id IS NULL;
GO

PRINT 'E-commerce Analytics Platform SQL setup script completed.';
GO
