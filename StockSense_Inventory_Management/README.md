# StockSense — Enterprise Inventory Management & Analytics System

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-lightgrey.svg)](https://flask.palletsprojects.com/)
[![Chart.js](https://img.shields.io/badge/Chart.js-4.4%2B-orange.svg)](https://www.chartjs.org/)
[![Power BI](https://img.shields.io/badge/Power_BI-Embedded-yellow.svg)](https://powerbi.microsoft.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> A modern, full-stack Inventory Management, Auditing, and Business Intelligence web application built with **Python, Flask, HTML5, CSS3, JavaScript, CSV flat-file persistence, and Microsoft Power BI**.

---

## 📌 Table of Contents
- [Project Overview](#-project-overview)
- [Problem Statement](#-problem-statement)
- [Objectives](#-objectives)
- [Key Features](#-key-features)
- [Technologies Used](#-technologies-used)
- [Project Architecture](#-project-architecture)
- [Dataset Description](#-dataset-description)
- [Project Directory Structure](#-project-directory-structure)
- [Installation & Setup](#-installation--setup)
- [How to Run the Application](#-how-to-run-the-application)
- [How to Access Pages Locally](#-how-to-access-pages-locally)
- [Power BI Integration](#-power-bi-integration)
- [Screenshots & UI Showcase](#-screenshots--ui-showcase)
- [Automated Testing](#-automated-testing)
- [Deployment Instructions](#-deployment-instructions)
- [Future Enhancements](#-future-enhancements)
- [Author & Acknowledgments](#-author--acknowledgments)

---

## 📖 Project Overview

**StockSense** is an enterprise-grade web application created to simplify inventory operations and provide actionable financial analytics. It allows warehouse managers and business analysts to monitor stock balances, execute instant Stock-In/Stock-Out transactions, track supplier procurement spend, receive low-stock reorder alerts, audit product expiration dates, and explore interactive visual dashboards.

The application uses an initial dataset of **1,000 product records** in `data/inventory.csv`, offering persistent flat-file CRUD (Create, Read, Update, Delete) capability without requiring external database setups.

---

## ⚠️ Problem Statement

Small-to-medium enterprises and warehouse departments often manage critical inventory data via static spreadsheets. This leads to:
1. **Stockouts & Overstocking**: Inability to anticipate when quantities drop below minimum safety reorder thresholds.
2. **Expired Goods & Losses**: Lack of automated tracking for perishable items and product shelf-life.
3. **Vendor Opacity**: Difficulty tracking total procurement spend across multiple suppliers.
4. **Poor Financial Visibility**: Manual calculation of holding costs, potential retail revenue, and category profit margins is slow and error-prone.

---

## 🎯 Objectives

- **Centralized Stock Control**: Provide real-time CRUD operations and instant stock adjustments.
- **Safety Automation**: Automatically flag items where $\text{Quantity} \le \text{Reorder\_Level}$.
- **Financial Intelligence**: Compute Total Inventory Cost Valuation, Potential Sales Revenue, and Gross Profit Margins in real time.
- **Spatial Logistics**: Visualize inventory allocation across warehouse bays (`A1` through `G2`).
- **Interactive BI Analytics**: Seamlessly integrate Microsoft Power BI for dynamic reporting.

---

## ✨ Key Features

- **Live Multi-Criteria Search & Filtering**: Instant search across Product ID, Name, Category, Supplier, and Warehouse Location.
- **Full CRUD Management**: Add, Edit, Delete, and Inspect products with automated next-ID generation (`P1001`, etc.).
- **Atomic Stock In & Stock Out**: One-click quantity receipts and dispatches with safety checks preventing negative stock.
- **Automated Reorder Alerts**: Real-time deficit calculations and restock cost estimates.
- **Shelf-Life & Expiration Audit**: 30-day and 60-day expiry timeline tracking.
- **Interactive Visualizations**: Powered by **Chart.js** (Category valuations, stock health donuts, supplier unit shares, warehouse allocations).
- **Printable Executive Audit Reports**: One-click printable view with complete financial summaries.
- **Power BI Embedded Report**: Live embedded reporting suite with full-screen mode.
- **Zero-Configuration Setup**: Direct CSV read/write engine requiring no external SQL servers.

---

## 🛠️ Technologies Used

| Layer | Technology / Library | Purpose |
|---|---|---|
| **Backend** | Python 3.10+, Flask 3.0+ | Server-side routing, CSV persistence, API endpoints |
| **Frontend** | HTML5, CSS3, JavaScript (ES6) | Responsive UI, live tables, modals, toast alerts |
| **Charts** | Chart.js 4.4+ | Interactive analytics charts and KPI breakdowns |
| **Icons & Fonts** | FontAwesome 6, Google Fonts (Inter) | Modern typography and dashboard iconography |
| **Data Engine** | CSV Flat-File (`data/inventory.csv`) | Persistent inventory dataset storage |
| **Business Intelligence** | Microsoft Power BI | Embedded interactive cloud analytics report |
| **Testing** | Python `unittest` | Automated unit test suite for routes and CRUD |

---

## 🏗️ Project Architecture

```mermaid
graph TD
    User["Web Browser (User Interface)"] <--> Frontend["HTML5 + CSS3 + Vanilla JS + Chart.js"]
    Frontend <--> FlaskApp["Flask Server (app.py)"]
    FlaskApp <--> CSVEngine["CSV Data Layer (data/inventory.csv)"]
    Frontend <--> PowerBI["Power BI Embedded Service (Cloud Iframe)"]
```

---

## 📊 Dataset Description

The primary dataset (`data/inventory.csv`) contains **1,000 product records** and **12 columns**:

| Column Name | Type | Description |
|---|---|---|
| `Product_ID` | String | Unique product code (e.g., `P0001` - `P1000`) |
| `Product_Name` | String | Commercial title of the product |
| `Category` | String | Product segment (*Electronics, Furniture, etc.*) |
| `Supplier` | String | Supplying vendor (*Tech Solutions, DataStore, etc.*) |
| `Purchase_Date` | Date | Stock procurement date (`YYYY-MM-DD`) |
| `Quantity` | Integer | Current available warehouse stock |
| `Unit_Price` | Float | Unit purchase cost price (₹) |
| `Selling_Price`| Float | Retail selling price (₹) |
| `Reorder_Level`| Integer | Safety threshold triggering low-stock alerts |
| `Stock_Status` | String | Health indicator (`In Stock` / `Low Stock`) |
| `Warehouse_Location` | String | Storage rack / bay (*A1 through G2*) |
| `Expiry_Date` | Date | Product shelf-life expiration date |

---

## 📁 Project Directory Structure

```text
Inventory_Management_Website/
│
├── app.py                     # Flask application & CSV CRUD engine
├── requirements.txt           # Python dependencies
├── README.md                  # Comprehensive documentation
├── .gitignore                 # Files excluded from Git tracking
│
├── data/
│   └── inventory.csv          # Primary CSV dataset (1,000 items)
│
├── static/
│   ├── css/
│   │   └── style.css          # Custom responsive CSS design system
│   ├── js/
│   │   ├── main.js            # Global UI, live clock, toasts, modal controllers
│   │   └── inventory.js       # Fast client-side datatable, search & AJAX CRUD
│   └── images/
│       └── .gitkeep           # Image asset directory
│
├── templates/
│   ├── base.html              # Master layout with topbar & sidebar navigation
│   ├── home.html              # 1. Home Overview & Executive KPIs
│   ├── inventory.html         # 2. Inventory Management (CRUD & Stock Adjustments)
│   ├── dashboard.html         # 3. Analytics Dashboard (Chart.js visualizations)
│   ├── suppliers.html         # 4. Supplier Analysis & Spend Breakdown
│   ├── warehouse.html         # 5. Purchase & Warehouse Bay Spatial Map
│   ├── reorder_expiry.html    # 6. Reorder Matrix & Expiry Tracker
│   ├── reports.html           # 7. Official Printable Audit Reports
│   ├── powerbi.html           # 8. Power BI Embedded Report Suite
│   └── about.html             # 9. About Project & Technical Specs
│
└── tests/
    └── test_app.py            # Automated unittest test suite
```

---

## ⚙️ Installation & Setup

### Prerequisites
- **Python 3.10** or higher installed on your computer.
- **Git** installed.

### Step 1: Clone the Repository
```bash
git clone https://github.com/your-username/inventory-management-system.git
cd inventory-management-system
```

### Step 2: Create a Virtual Environment (Recommended)
```bash
# On Windows:
python -m venv venv
venv\Scripts\activate

# On macOS/Linux:
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🚀 How to Run the Application

Start the Flask development server:
```bash
python app.py
```

You should see output similar to:
```text
============================================================
       STOCKSENSE — INVENTORY MANAGEMENT & ANALYTICS
============================================================
Server starting on http://127.0.0.1:5000

 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

---

## 🌐 How to Access Pages Locally

Open your browser and navigate to the following endpoints:

| Page | URL Route | Description |
|---|---|---|
| **Home Overview** | `http://127.0.0.1:5000/` | KPI cards, quick actions & critical stock list |
| **Inventory CRUD** | `http://127.0.0.1:5000/inventory` | Search, filter, pagination, Add/Edit/Delete/Stock-In/Out |
| **Analytics Dashboard** | `http://127.0.0.1:5000/dashboard` | Visual charts for category capital, margins, health |
| **Supplier Analysis** | `http://127.0.0.1:5000/suppliers` | Vendor procurement spend, unit shares & directory |
| **Purchase & Warehouse**| `http://127.0.0.1:5000/warehouse` | Spatial storage bay map (A1 to G2) & unit density |
| **Reorder & Expiry** | `http://127.0.0.1:5000/reorder-expiry` | Safety stock deficit queue & shelf-life timeline |
| **Executive Reports** | `http://127.0.0.1:5000/reports` | Printable official inventory valuation audit |
| **Power BI Suite** | `http://127.0.0.1:5000/powerbi` | Embedded interactive Power BI report player |
| **About Project** | `http://127.0.0.1:5000/about` | Architecture, tech stack & academic details |

---

## 📊 Power BI Integration

The application embeds an interactive Microsoft Power BI report inside `templates/powerbi.html`.
- **Custom Embed Link**: Set the environment variable `POWER_BI_EMBED_URL` to point to your published Power BI report.
- **Zero Credentials Exposure**: No passwords or private tokens are stored in the codebase.
- **Sync Features**: Real-time KPI summary bar synchronizing key valuation metrics alongside the cloud iframe.

---

## 🖼️ Screenshots & UI Showcase

*(Place screenshots of your dashboard here when publishing)*

| Home Overview | Inventory Management |
|:---:|:---:|
| ![Home Screenshot](static/images/screenshot_home.png) | ![Inventory Screenshot](static/images/screenshot_inventory.png) |

| Analytics Dashboard | Power BI Suite |
|:---:|:---:|
| ![Dashboard Screenshot](static/images/screenshot_dashboard.png) | ![Power BI Screenshot](static/images/screenshot_powerbi.png) |

---

## 🧪 Automated Testing

Run the built-in unit tests to verify all routes, CSV operations, and CRUD endpoints:
```bash
python -m unittest discover tests
```

Output:
```text
.....
----------------------------------------------------------------------
Ran 5 tests in 1.70s

OK
```

---

## 🚢 Deployment Instructions

### Deploy to Render / Railway / Heroku
1. Ensure `requirements.txt` includes `gunicorn`.
2. Set your start command:
   ```bash
   gunicorn app:app
   ```
3. Set environment variable `SECRET_KEY` in your cloud platform dashboard.

---

## 🔮 Future Enhancements

- [ ] Role-Based Access Control (Admin, Warehouse Clerk, Auditor).
- [ ] Barcode / QR Code scanning for instant Stock-In and Stock-Out.
- [ ] Email / SMS automated alerts when items hit critical reorder thresholds.
- [ ] Automated weekly PDF inventory digest export.

---

## 📜 License

This project is open-source and available under the [MIT License](LICENSE).
