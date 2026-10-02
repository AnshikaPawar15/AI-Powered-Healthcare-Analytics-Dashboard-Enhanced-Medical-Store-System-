<![CDATA[<div align="center">

# 🏥 MediSmart – AI-Powered Online Medicine Store & Healthcare Analytics Platform

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.2+-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.15+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Plotly](https://img.shields.io/badge/Plotly-5.10+-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com)
[![Scikit Learn](https://img.shields.io/badge/Scikit--Learn-1.0+-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![Vercel](https://img.shields.io/badge/Vercel-Deploy-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://vercel.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

**A full-stack healthcare platform combining an online medicine e-commerce store with AI-powered symptom chatbot, secure user authentication, admin inventory management, and a Streamlit analytics dashboard featuring ML-based sales forecasting and geographic insights.**

[🚀 Live Demo](#-deployment) · [📖 Documentation](#-project-architecture) · [🐛 Report Bug](../../issues) · [✨ Request Feature](../../issues)

</div>

---

## 📑 Table of Contents

- [✨ Highlights](#-highlights)
- [🏗️ Project Architecture](#️-project-architecture)
- [📂 Directory Structure](#-directory-structure)
- [🛠️ Tech Stack](#️-tech-stack)
- [⚡ Core Features](#-core-features)
  - [🛒 Online Medicine Shop (Flask)](#-1-online-medicine-shop-flask-web-app)
  - [📊 Analytics Dashboard (Streamlit)](#-2-ai-analytics-dashboard-streamlit-web-app)
- [🗄️ Database Schema](#️-database-schema)
- [🔗 API Routes Reference](#-api-routes-reference)
- [🚀 Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Running the Application](#running-the-application)
- [🌐 Deployment](#-deployment)
- [🤖 AI Chatbot – How It Works](#-ai-chatbot--how-it-works)
- [👑 Admin Panel Guide](#-admin-panel-guide)
- [🎨 Design System](#-design-system)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)

---

## ✨ Highlights

| Feature | Description |
|---------|-------------|
| 🛍️ **E-Commerce Medicine Store** | Full shopping cart, checkout, invoice generation with stock validation |
| 🤖 **AI Symptom Chatbot** | Keyword-based symptom matcher with medicine recommendations & self-care tips |
| 📊 **Analytics Dashboard** | Interactive Plotly charts with KPIs, heatmaps, 3D scatter plots & geographic maps |
| 🔮 **ML Sales Forecasting** | Linear Regression model predicting future medicine demand trends |
| 🌓 **Dark/Light Theme** | Neumorphic design system with persistent theme toggle via `localStorage` |
| 👑 **Admin Panel** | Inventory CRUD, stock alerts, expiry warnings, order audit logs, CSV uploads |
| ❤️ **Wishlist System** | Bookmark medicines with AJAX-powered toggle buttons |
| ⭐ **Review & Rating** | User-submitted star ratings with computed averages on catalog cards |
| 🔐 **Secure Auth** | Password hashing with `werkzeug.security` (PBKDF2-SHA256) |
| 🧾 **Invoice Generation** | Printable post-checkout purchase receipt summaries |
| 🚀 **Vercel Ready** | Pre-configured `vercel.json` for serverless deployment |

---

## 🏗️ Project Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     CLIENT (Browser)                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Jinja2 HTML Templates + Neumorphic CSS + JS        │   │
│  │  (Theme Toggle · AJAX Wishlist · Chat Interface)     │   │
│  └──────────────┬───────────────────────────────────────┘   │
└─────────────────┼───────────────────────────────────────────┘
                  │ HTTP Requests
                  ▼
┌─────────────────────────────────────────────────────────────┐
│              FLASK WEB SERVER (app.py)                       │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Routes: Home · Cart · Auth · Admin · Chat · Wishlist │ │
│  │  Middleware: Session Validation (before_request)       │ │
│  │  Security: Werkzeug Password Hashing (PBKDF2)        │ │
│  └────────────────────┬───────────────────────────────────┘ │
│                       │                                     │
│  ┌────────────────────▼───────────────────────────────────┐ │
│  │           SQLite Database (database.db)                │ │
│  │  Tables: users · medicines · cart · orders ·           │ │
│  │          order_items · reviews · wishlist               │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│        STREAMLIT ANALYTICS DASHBOARD (dashboard.py)         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Tab 1: Overview & KPI (Bar Charts · Heatmaps)        │ │
│  │  Tab 2: Prediction & Insights (Linear Regression · ML)│ │
│  │  Tab 3: Geographic Insights (3D Scatter · Maps)       │ │
│  │  Data Source: data/sales.csv                          │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## 📂 Directory Structure

```
MediSmart-Healthcare-Platform/
│
├── 📁 dashboard/                    # Streamlit Analytics Module
│   ├── dashboard.py                 # Multi-tab analytics dashboard with ML forecasting
│   └── requirements.txt             # Dashboard-specific dependencies
│
├── 📁 data/                         # Data Assets
│   └── sales.csv                    # Historical sales dataset (25 records across 8 cities)
│
├── 📁 static/                       # Static Assets
│   ├── style.css                    # Neumorphic design system (542 lines, CSS variables, dark mode)
│   └── Logo.png                     # Brand logo image
│
├── 📁 templates/                    # Jinja2 HTML Templates (10 pages)
│   ├── index.html                   # Homepage: catalog grid, search, sort, filters, trending
│   ├── cart.html                    # Shopping cart with quantity display & checkout
│   ├── chat.html                   # AI Symptom Chatbot with suggestion templates
│   ├── login.html                   # User login form with secure authentication
│   ├── register.html                # New user registration form
│   ├── admin.html                   # Admin dashboard: inventory, alerts, orders, CSV upload
│   ├── medicine_details.html        # Detailed medicine profile: uses, side effects, alternatives
│   ├── wishlist.html                # User's bookmarked medicines display
│   ├── invoice.html                 # Printable purchase receipt
│   └── profile.html                 # User profile with order history
│
├── app.py                           # 🔥 Core Flask application (827 lines, 20+ routes)
├── requirements.txt                 # Python dependencies (Flask, Werkzeug, Gunicorn)
├── vercel.json                      # Vercel serverless deployment configuration
├── .gitignore                       # Git exclusion rules
├── Logo.png                         # Store banner logo
└── README.md                        # Project documentation (this file)
```

---

## 🛠️ Tech Stack

### Backend
| Technology | Purpose |
|-----------|---------|
| **Python 3.9+** | Core programming language |
| **Flask 2.2+** | Lightweight WSGI web framework |
| **SQLite 3** | Embedded relational database (zero-config) |
| **Werkzeug 2.2+** | Password hashing (PBKDF2-SHA256), security utilities |
| **Gunicorn 20.1+** | Production WSGI HTTP server |
| **Jinja2** | Server-side HTML templating engine |

### Frontend
| Technology | Purpose |
|-----------|---------|
| **HTML5** | Semantic page structure (10 templates) |
| **CSS3 (Custom Properties)** | Neumorphic design system with CSS variables |
| **Vanilla JavaScript** | Theme toggle, AJAX chat, dynamic interactions |
| **DM Sans + Plus Jakarta Sans** | Google Fonts typography system |

### Analytics & ML
| Technology | Purpose |
|-----------|---------|
| **Streamlit 1.15+** | Interactive analytics dashboard framework |
| **Plotly 5.10+** | Charts: bar, heatmap, 3D scatter, geographic maps |
| **Pandas 1.4+** | Data manipulation & CSV processing |
| **Scikit-learn 1.0+** | Linear Regression sales forecasting model |
| **NumPy 1.21+** | Numerical computation for ML pipeline |

### Deployment
| Technology | Purpose |
|-----------|---------|
| **Vercel** | Serverless Flask deployment (pre-configured) |
| **Git** | Version control |

---

## ⚡ Core Features

### 🛒 1. Online Medicine Shop (Flask Web App)

#### 🏠 Homepage & Catalog
- **Responsive 3-Column Grid**: Medicine cards with emoji-based category icons, pricing, stock status, and wishlist toggles
- **🔍 Advanced Search**: Real-time text search with autocomplete API endpoint (`/search/autocomplete`)
- **⚙️ Multi-Criteria Filtering**: Sort by name (A-Z/Z-A), price (Low-High/High-Low), max price cap, in-stock only filter
- **🔥 Trending Remedies**: Top 3 highest-rated medicines highlighted with accent borders
- **🆕 Recently Viewed**: Session-based tracking of last 4 viewed medicine profiles

#### 🛍️ Shopping & Checkout
- **Isolated User Carts**: Each registered user has a dedicated persistent cart (no data collisions)
- **Stock Validation**: Real-time stock checks before adding to cart and during checkout
- **Quantity Management**: Automatic quantity increment for duplicate cart additions
- **🧾 Invoice Generation**: Post-checkout printable receipt with itemized breakdown, customer name, and timestamps

#### 🔐 Authentication & Security
- **Secure Registration**: Unique username enforcement with PBKDF2-SHA256 password hashing
- **Session Management**: Flask session cookies with `before_request` middleware for stale session detection
- **Auto-Redirect**: Logged-in users are redirected away from login/register pages

#### 💊 Medicine Profiles
- **Detailed Information**: Primary uses, potential side effects, high-alert warnings
- **Generic Alternatives**: Automatic discovery of medicines sharing the same active ingredient (generic compound)
- **⭐ Review & Rating System**: User-submitted star ratings (1-5) with computed average displayed on detail pages

#### ❤️ Wishlist System
- **Toggle Bookmarks**: AJAX-powered wishlist toggle with heart icon state management
- **Dedicated Page**: Full wishlist view with medicine cards, ratings, and quick-action buttons

#### 🤖 AI Symptom Chatbot
- **Keyword-Based Matching**: Maps 19 symptom keywords to appropriate medicines from the database
- **Rich Responses**: HTML-formatted replies with medicine links, pricing, stock status, and purchase buttons
- **💡 Self-Care Tips**: Context-aware health advice based on matched symptom categories
- **Quick Templates**: Pre-built suggestion buttons for common symptom queries
- **⚠️ Disclaimer**: Auto-appended medical disclaimer on all recommendations

#### 👑 Admin Control Panel
- **📊 KPI Metrics**: Total products, low stock count, expiring soon count, active customers
- **🚨 Inventory Alerts**: Automatic notifications for medicines with stock < 15 and expiry within 30 days
- **CRUD Operations**: Add new medicines, update price/stock inline, delete products with confirmation
- **🛍️ Order Audit Logs**: Complete order history with customer names, totals, dates, and invoice links
- **📊 CSV Upload**: Upload revised `sales.csv` data for the analytics dashboard

#### 🌓 Theme System
- **Light/Dark Mode**: Full neumorphic design with CSS variable swapping
- **Persistent Preference**: Theme choice saved in `localStorage` and applied before page render (no flash)

---

### 📊 2. AI Analytics Dashboard (Streamlit Web App)

#### Tab 1: Overview & KPI
- **Key Performance Indicators**: Total Sales, Average Sales, Maximum Transaction metrics
- **📊 City Sales Comparison**: Grouped bar chart comparing medicine sales across cities
- **🔥 Demand Heatmap**: Pivot table visualizing monthly medicine demand intensity (Viridis color scale)
- **🎬 Monthly Animation**: Animated scatter plot showing month-by-month sales progression
- **📋 Filtered Data Table**: Live-updated dataframe based on sidebar filter selections

#### Tab 2: Prediction & ML Insights
- **📈 Linear Regression Forecasting**: Trained model projecting sales for future months (Jul-Dec)
- **🤖 Smart Recommendation Engine**: Disease-to-medicine mapping based on historical frequency
- **💡 Strategic Insights**: Auto-detected top-selling medicine and highest-revenue city
- **🚨 Outlier Detection**: Statistical anomaly detection (> 2 standard deviations from mean)
- **📥 CSV Export**: One-click download of filtered dataset

#### Tab 3: Geographic Insights
- **🌐 3D Scatter Analytics**: Interactive 3D visualization (Month x Medicine x Sales, colored by Disease)
- **🌍 Regional Demand Map**: OpenStreetMap-powered geographic sales bubble map across 8 Indian cities

#### Sidebar Filters
- City selection, Medicine selection, Month multi-select, Medicine text search

---

## 🗄️ Database Schema

The SQLite database (`database.db`) is auto-generated on first run with 7 tables:

```sql
-- 💊 Medicines Catalog (pre-seeded with 15 items)
CREATE TABLE medicines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    price INTEGER,
    stock INTEGER DEFAULT 50,
    expiry_date TEXT,
    uses TEXT,
    side_effects TEXT,
    warnings TEXT,
    generic_name TEXT
);

-- 🛒 Shopping Cart (user-isolated)
CREATE TABLE cart (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    name TEXT,
    price INTEGER,
    quantity INTEGER DEFAULT 1
);

-- 👤 Users (admin pre-seeded)
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT  -- PBKDF2-SHA256 hash
);

-- ⭐ Product Reviews
CREATE TABLE reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    medicine_id INTEGER,
    username TEXT,
    rating INTEGER,      -- 1 to 5
    review_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 📦 Orders
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    total_price INTEGER,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 📦 Order Line Items
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    medicine_name TEXT,
    price INTEGER,
    quantity INTEGER
);

-- ❤️ Wishlist (unique per user-medicine pair)
CREATE TABLE wishlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    medicine_id INTEGER,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(medicine_id) REFERENCES medicines(id),
    UNIQUE(user_id, medicine_id)
);
```

### Pre-Seeded Data
- **15 Medicines**: Paracetamol, Crocin, Aspirin, Ibuprofen, Amoxicillin, Azithromycin, Cetirizine, Dolo 650, Metformin, Atorvastatin, Pantoprazole, Omeprazole, ORS, Vitamin C, Vitamin D3
- **Admin Account**: Username `admin` / Password `admin123`
- **Schema Auto-Migration**: Detects missing columns and recreates tables cleanly

---

## 🔗 API Routes Reference

### Public Routes
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Homepage with catalog, search, filters, trending & recently viewed |
| `GET` | `/search/autocomplete?q=` | JSON autocomplete suggestions (limit 5) |
| `GET` | `/medicine/<id>` | Medicine detail page with reviews & alternatives |
| `GET` | `/chat` | AI Symptom Chatbot page |
| `POST` | `/chat/message` | JSON API - process symptom message, return recommendations |

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET/POST` | `/register` | User registration form & handler |
| `GET/POST` | `/login` | User login form & handler |
| `GET` | `/logout` | Clear session & redirect to home |

### User Routes (Login Required)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/add/<id>` | Add medicine to cart (auto-increment quantity) |
| `GET` | `/cart` | View shopping cart with totals |
| `GET` | `/remove/<id>` | Remove item from cart |
| `GET` | `/clear` | Clear entire cart |
| `POST` | `/checkout` | Process order, deduct stock, generate invoice |
| `GET` | `/invoice/<order_id>` | View printable invoice receipt |
| `GET` | `/profile` | User profile with order history |
| `GET` | `/wishlist` | View bookmarked medicines |
| `GET/POST` | `/wishlist/toggle/<med_id>` | Toggle wishlist bookmark (supports AJAX) |
| `POST` | `/medicine/<id>/review` | Submit star rating & review text |

### Admin Routes (Admin Only)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET/POST` | `/admin` | Admin dashboard (view inventory, add medicines) |
| `POST` | `/admin/update/<id>` | Update medicine price & stock |
| `GET` | `/admin/delete/<id>` | Delete medicine from inventory |
| `POST` | `/admin/upload_csv` | Upload sales CSV for analytics dashboard |

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.9+** installed ([Download](https://python.org/downloads))
- **pip** package manager (included with Python)
- **Git** for version control ([Download](https://git-scm.com))

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/MediSmart-Healthcare-Platform.git
   cd MediSmart-Healthcare-Platform
   ```

2. **Create & activate a virtual environment**
   ```bash
   # Windows (PowerShell)
   python -m venv .venv
   .\.venv\Scripts\Activate

   # macOS / Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install Flask app dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Analytics Dashboard dependencies** *(optional)*
   ```bash
   pip install -r dashboard/requirements.txt
   ```

### Running the Application

#### 🔹 Flask Web Shop (Port 5000)
```bash
python app.py
```
Open your browser at: **http://127.0.0.1:5000/**

> **Default Admin Credentials:**
> - Username: `admin`
> - Password: `admin123`

#### 🔹 Streamlit Analytics Dashboard (Port 8501)
Open a **separate terminal**, activate the virtual environment, and run:
```bash
streamlit run dashboard/dashboard.py
```
The dashboard will auto-open at: **http://localhost:8501/**

---

## 🌐 Deployment

### Vercel (Pre-Configured)

The project includes a ready-to-use `vercel.json` configuration:

```json
{
  "version": 2,
  "builds": [
    { "src": "app.py", "use": "@vercel/python" }
  ],
  "routes": [
    { "src": "/(.*)", "dest": "app.py" }
  ]
}
```

**Deploy Steps:**
1. Install Vercel CLI: `npm i -g vercel`
2. Login: `vercel login`
3. Deploy: `vercel --prod`

> ⚠️ **Note:** On Vercel, the SQLite database uses `/tmp/database.db` (ephemeral storage). Data resets on cold starts. The app detects the `VERCEL=1` environment variable automatically.

---

## 🤖 AI Chatbot – How It Works

The chatbot uses a **keyword-based symptom matching engine** that maps user-described symptoms to medicines in the catalog:

```
User Input → Lowercase & Tokenize → Match Against 19 Keywords → Fetch Medicines from DB
                                                                         ↓
                          Generate HTML Response ← Add Self-Care Tips ← Deduplicate Results
```

### Supported Symptom Keywords

| Keyword | Matched Medicines |
|---------|-------------------|
| `fever` | Paracetamol, Crocin, Dolo 650 |
| `headache` | Paracetamol, Crocin, Ibuprofen |
| `pain` | Paracetamol, Crocin, Ibuprofen, Dolo 650 |
| `toothache` | Ibuprofen |
| `cold`, `cough` | Cetirizine, Azithromycin |
| `allergy`, `sneez` | Cetirizine |
| `acid`, `ulcer`, `heartburn` | Pantoprazole, Omeprazole |
| `dehydrat`, `diarrhea`, `vomit` | ORS |
| `sugar`, `diabetes` | Metformin |
| `cholesterol` | Atorvastatin |
| `infect` | Amoxicillin, Azithromycin |
| `immunity`, `vitamin` | Vitamin C, Vitamin D3 |

---

## 👑 Admin Panel Guide

1. **Login** with admin credentials (`admin` / `admin123`)
2. You'll be auto-redirected to the **Admin Dashboard**

### Available Admin Actions

| Action | How |
|--------|-----|
| **View Metrics** | KPI pills show total products, low stock, expiring soon, active customers |
| **Add Medicine** | Fill the "Add New Medicine" form on the right sidebar |
| **Update Price/Stock** | Edit values inline in the inventory table → click **Save** |
| **Delete Medicine** | Click **Delete** button → confirm in browser dialog |
| **View Orders** | Scroll to "Order Checkout Logs" table at bottom |
| **View Invoice** | Click "View Invoice 🧾" on any order row |
| **Upload CSV** | Use "Upload Dashboard CSV" form to update analytics data |
| **Low Stock Alerts** | Auto-displayed for items with stock < 15 units |
| **Expiry Alerts** | Auto-displayed for items expiring within 30 days |

---

## 🎨 Design System

### Neumorphic UI Architecture

The platform uses a custom **neumorphic (soft UI) design system** built entirely with CSS custom properties:

| Token | Light Mode | Dark Mode |
|-------|-----------|-----------|
| `--bg-app` | `#E0E5EC` | `#1e222b` |
| `--text-primary` | `#3D4852` | `#ecf0f1` |
| `--accent` | `#6C63FF` (Soft Violet) | Same |
| `--accent-success` | `#38B2AC` (Teal) | Same |
| `--accent-danger` | `#E53E3E` (Soft Red) | Same |
| `--accent-warning` | `#DD6B20` (Orange) | Same |

### Typography
- **Headings**: Plus Jakarta Sans (700-800 weight)
- **Body Text**: DM Sans (variable weight)

### Component Library
- `neu-card` – Elevated neumorphic cards (32px border radius)
- `neu-btn` – Tactile buttons with press/depress shadow states
- `neu-btn-primary` – Violet gradient CTA buttons
- `neu-btn-success` – Teal action buttons
- `neu-btn-danger` – Red destructive action buttons
- `neu-input` – Inset shadow input wells
- `neu-table` – Floating-row neumorphic data tables
- `medicine-card` – Product cards with hover lift animation
- `chat-container` – AI chatbot interface shell
- `metric-pill` – KPI metric display badges

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/amazing-feature`
3. **Commit** your changes: `git commit -m 'Add amazing feature'`
4. **Push** to the branch: `git push origin feature/amazing-feature`
5. **Open** a Pull Request

### Development Guidelines
- Follow existing neumorphic design patterns for new UI components
- Use CSS custom properties (`var(--token)`) instead of hard-coded colors
- Add appropriate flash messages for user feedback
- Validate user authentication before protected route operations
- Test both light and dark mode for any UI changes

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">

**Built with ❤️ using Flask, Streamlit & AI**

⭐ Star this repo if you found it useful!

</div>
