# Inventory Management System

A professional, browser-based inventory management application built with **Python, Flask, HTML, CSS, JavaScript and JSON files**. It is designed around the Project Studio assessment requirements and demonstrates relational database concepts using Python data structures rather than a database server.

> **Storage requirement:** This project intentionally uses eight JSON files. SQL Server, MySQL and PostgreSQL are not required.

## Project Overview

StockPilot provides a central dashboard from which a retail store can manage product categories, suppliers, products, purchases, sales, stock adjustments, relationship queries, filters, sorting and management reports. The frontend communicates with a Python Flask REST API. Business records are stored as lists of dictionaries and persisted to JSON.

## System Features

- **Dashboard:** product, category and supplier counts; stock totals; inventory value; revenue; low-stock and out-of-stock indicators; recent sales.
- **Category management:** add, list, search, update and protected delete.
- **Supplier management:** add, list, search by name/ID, update and protected delete.
- **Product management:** add, list, search by name/ID, update and protected delete; category/supplier foreign-key validation; price and quantity validation.
- **Purchase management:** select a supplier, add multiple products, calculate subtotals and total, confirm purchase, increase stock, create `IN` movements and view purchase history.
- **Sales management:** enter customer name, add multiple products, calculate totals, validate all requested stock before confirmation, deduct stock, create `OUT` movements and show a sale receipt.
- **Stock control:** current stock, manual increase/decrease with a reason, low-stock and out-of-stock identification, complete movement history.
- **Relationship reports:** product/category/supplier, purchase/supplier/items/products, sale/items/products, and product/stock movement joins; five required relationship query demonstrations.
- **Filtering:** category, supplier, minimum/maximum selling price, available/low/out-of-stock, and product search.
- **Sorting:** product name A–Z/Z–A, selling price ascending/descending, available quantity ascending/descending and purchase price.
- **Analytics:** inventory, supplier, sales and purchase reports, grouped totals and best-selling / most-purchased product calculations.

## Database Design

The application has eight entities. Each record has a unique primary key. Related records store IDs instead of duplicating names and descriptions.

| Entity / JSON file | Primary key | Important foreign keys and fields |
|---|---|---|
| Categories | `category_id` | `category_name`, `description` |
| Suppliers | `supplier_id` | `supplier_name`, `contact_person`, `phone`, `email`, `address` |
| Products | `product_id` | `category_id`, `supplier_id`, `product_name`, prices, `quantity`, `reorder_level` |
| Purchases | `purchase_id` | `supplier_id`, `purchase_date`, `total_amount`, `status` |
| Purchase Items | `purchase_item_id` | `purchase_id`, `product_id`, `quantity`, `unit_cost`, `subtotal` |
| Sales | `sale_id` | `customer_name`, `sale_date`, `total_amount` |
| Sale Items | `sale_item_id` | `sale_id`, `product_id`, `quantity`, `unit_price`, `subtotal` |
| Stock Movements | `movement_id` | `product_id`, `movement_type`, `quantity`, `reference_id`, `movement_date`, `reason` |

### Relationship cardinalities

- Category → Products: one-to-many.
- Supplier → Products: one-to-many.
- Supplier → Purchases: one-to-many.
- Purchase → Purchase Items: one-to-many.
- Product → Purchase Items: one-to-many.
- Sale → Sale Items: one-to-many.
- Product → Sale Items: one-to-many.
- Product → Stock Movements: one-to-many.
- Purchases ↔ Products and Sales ↔ Products are many-to-many relationships implemented through their respective item entities.

### ER Diagram

![Inventory ER diagram](database_design/inventory_erd.png)

Editable Mermaid source: [`database_design/inventory_erd.mmd`](database_design/inventory_erd.mmd).

## Join Operations

Join-like operations are implemented in Python by matching primary and foreign key values across lists of dictionaries.

Examples:
- Product listing resolves `category_id` to `category_name` and `supplier_id` to `supplier_name`.
- Purchase history matches `purchase_id` to purchase items, then `product_id` to product names and `supplier_id` to supplier names.
- Sales history matches `sale_id` to sale items and product names.
- Stock movement history resolves each `product_id` to its product name.

The relationship query screen demonstrates:
1. Products in a selected category.
2. Products supplied by a selected supplier.
3. Purchase records for a supplier.
4. Items in a selected sale.
5. Purchase, sale and stock movement transactions for a product.

## Filtering and Sorting

The Filter & Sort page supports category and supplier filters, price range, stock availability and search by product name/ID. Sort options include name A–Z/Z–A, selling price low-to-high/high-to-low, quantity ascending/descending and purchase price. Python's `sorted()` function and explicit key functions are used in the service layer.

Example: choose a category, enter minimum and maximum selling prices, select available stock, and sort selling price from high to low.

## Python Concepts Used

- Variables, strings, numeric types, conditions, loops and functions.
- Lists, dictionaries, nested dictionaries and lists of dictionaries.
- Unique IDs, primary/foreign keys, one-to-many and many-to-many relationships.
- Referential integrity checks and ID-based join-like operations.
- Searching, filtering, sorting, aggregation, grouping and calculations.
- Input validation and custom exceptions.
- JSON reading/writing, startup loading, automatic file creation and corrupted-file handling.
- Flask routes and HTTP methods to connect the browser interface to Python services.

## Project Structure

```text
python-project-studio-inventory/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── models/                    # Reserved for future domain model classes
├── services/
│   ├── data_service.py        # JSON persistence
│   └── inventory_service.py   # Business logic and reporting
├── data/
│   ├── categories.json
│   ├── suppliers.json
│   ├── products.json
│   ├── purchases.json
│   ├── purchase_items.json
│   ├── sales.json
│   ├── sale_items.json
│   └── stock_movements.json
├── templates/
│   ├── index.html
│   └── error.html
├── static/
│   ├── css/style.css
│   └── js/app.js
├── database_design/
│   ├── inventory_erd.png
│   └── inventory_erd.mmd
├── screenshots/
│   └── README.md
└── tests/
    └── test_inventory.py
```

## Installation and Execution

### Requirements
- Python 3.10 or newer.
- pip.
- A modern browser.
- No SQL database server is needed.

### Windows setup

1. Extract the ZIP file.
2. Open the project folder in VS Code or a terminal.
3. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Start the application:

```bash
python app.py
```

6. Open `http://127.0.0.1:5000` in your browser.

The eight JSON files are created automatically when the application first starts. Changes are saved to disk. Keep a backup of the `data/` directory.

## Sample Input and Output

Example product:
- Product name: Wireless Mouse
- Category: Electronics
- Supplier: Acme Supplies
- Purchase price: Rs. 500
- Selling price: Rs. 800
- Opening quantity: 20
- Reorder level: 5

Example purchase: receive 10 units at Rs. 480 each. Purchase subtotal = Rs. 4,800. Stock changes from 20 to 30 and an `IN` movement is recorded.

Example sale: sell 2 units at Rs. 800 each. Sale total = Rs. 1,600. Stock changes from 30 to 28 and an `OUT` movement is recorded. If requested quantity exceeds stock, the transaction is rejected without changing stock.

## Screenshots


### 1. Dashboard

The dashboard provides a quick overview of the inventory system, displaying important business statistics and stock information. It helps users monitor inventory performance and access different management sections easily.

![Dashboard](screenshots/01-dashboard.png)

### 2. Category Management

The category management section allows users to organize products into different categories. Users can add, view, and manage categories to maintain a well-structured inventory.

![Categories](screenshots/02-categories.png)

### 3. Supplier Management

The supplier management section stores and organizes supplier information. It helps users maintain supplier records and associate suppliers with inventory products and purchases.

![Suppliers](screenshots/03-suppliers.png)

### 4. Product Management

The product management section allows users to add and manage inventory items with details such as product name, category, supplier, purchase price, and selling price. It also helps users monitor available stock quantities.

![Products](screenshots/04-products.png)

### 5. Product Details

This section displays detailed information about individual inventory products, including their category, supplier, pricing, and stock levels. It helps users maintain accurate product records.

![Product Details](screenshots/05-product-details.png)

### 6. Purchase Management

The purchase management section allows users to record incoming stock and maintain purchase transactions. It helps track purchased products, quantities, costs, and supplier-related information.

![Purchases](screenshots/06-purchases.png)

### 7. Sales and Receipt

The sales section allows users to record product sales and generate transaction receipts. It helps maintain sales records and track outgoing inventory quantities.

![Sales Receipt](screenshots/07-sales-receipt.png)

### 8. Stock Control

The stock control section helps users monitor current inventory levels and record stock adjustments. It also supports tracking stock movements and identifying products that require restocking.

![Stock Control](screenshots/08-stock-control.png)

### 9. Product Relationships

This section demonstrates the relationships between products, categories, and suppliers. It shows how inventory records are organized and connected within the application.

![Product Relationships](screenshots/09-product-relationships.png)

### 10. Purchase and Sales Relationships

This view demonstrates how purchase and sales records are connected with their related transaction details. It helps illustrate the structure of inventory transactions and their associated records.

![Purchase and Sales Joins](screenshots/10-purchase-sales-joins.png)

### 11. Filtering and Sorting

The filtering and sorting functionality helps users find specific inventory records quickly. It makes product management easier by organizing information according to selected criteria.

![Filtering and Sorting](screenshots/11-filter-sort.png)

### 12. Reports

The reports section provides useful inventory and sales information for monitoring business activity. It helps users review stock status, sales performance, and other important inventory statistics.

![Reports](screenshots/12-reports.png)

### 13. JSON Data Storage

This screenshot demonstrates how application records are stored in JSON files. The JSON-based storage system keeps inventory data organized and allows the application to save and retrieve records without requiring a SQL database.

![JSON Data](screenshots/13-json-data.png)



The `screenshots/` folder contains a capture checklist. Run the application and capture genuine screenshots of the dashboard, each CRUD operation, purchase confirmation/history, sale receipt, stock adjustments/movements, relationship queries, filters/sorts, reports and JSON records. Add the actual screenshots to that folder and embed them here before submission. **No fabricated screenshots are included.**

## Testing and Test Results

Run the automated test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

The test suite includes 15 test cases:

| # | Test case | Expected result |
|---:|---|---|
| 1 | Create category | Category saved |
| 2 | Create supplier | Supplier saved |
| 3 | Create product with valid foreign keys | Product saved with references |
| 4 | Duplicate category | Rejected |
| 5 | Invalid category foreign key | Rejected |
| 6 | Delete category containing products | Rejected |
| 7 | Confirm purchase | Stock increases |
| 8 | Purchase movement | `IN` movement created |
| 9 | Confirm sale with available stock | Stock decreases |
| 10 | Sale exceeding available stock | Rejected; stock unchanged |
| 11 | Sale movement | `OUT` movement created |
| 12 | Manual stock adjustment | Quantity and reason recorded |
| 13 | Product join report | Category name resolved |
| 14 | Low-stock filter | Matching low-stock records returned |
| 15 | Delete product with stock history | Rejected |

**Test status:** The tests are included and should be run in the target environment. Record the actual pass/fail output after running them; do not claim a test passed unless it has been executed successfully.

## Limitations and Future Improvements

- This is a local single-user learning project; JSON files are not intended for high-concurrency production use.
- Authentication, role-based access, audit login history and cloud hosting are not included.
- Charts, barcode scanning, CSV/PDF export, automated backups and multi-warehouse stock can be added later.
- Screenshots must be captured from the user's own running application.
- For production deployment, consider a transactional database and stronger authentication/security controls.

## Author Details

Update the following placeholders before publishing the GitHub repository:

- **Full name:** [Muhammad Talha Tahir]
- **GitHub username:** [muhammadtalhatahir]
- **Email address:** [muhammadtalhatahir01@gmail.com]

## GitHub Repository

Recommended public repository name: `python-project-studio-inventory`

```bash
git init
git add .
git commit -m "Build Inventory Management System"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/python-project-studio-inventory.git
git push -u origin main
```

---
Built as an individual Project Studio assessment submission.

### Starter catalogue
On the first visit, the app automatically adds 15 common product categories and 8 example wholesale sourcing websites (Alibaba.com, AliExpress, 1688.com, Made-in-China.com, Global Sources, DHgate, TradeKey and Wholesale Central) if the catalogue is empty. A supplier is optional when adding a product; category remains required. These websites are examples only—verify seller reliability, shipping, import duties and payment protections before ordering.
