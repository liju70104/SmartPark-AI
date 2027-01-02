<div align="center">

# 🅿️ SmartPark AI

### Intelligent Parking Management & Automation System

**Discover Parking • Reserve Smarter • Automate Operations**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-Frontend-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer_Vision-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![Scikit Learn](https://img.shields.io/badge/Scikit_Learn-Machine_Learning-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)

![OpenStreetMap](https://img.shields.io/badge/OpenStreetMap-Mapping-7EBC6F?style=for-the-badge&logo=openstreetmap&logoColor=white)
![Tests](https://img.shields.io/badge/Latest_Tests-12%2F12_Passed-2EA44F?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Software_Prototype-14B8A6?style=for-the-badge)
![Payments](https://img.shields.io/badge/Payments-Simulation_Only-FF9800?style=for-the-badge)

---

### 🌍 Intelligent Parking. Seamless Automation. Smarter Mobility.

[Overview](#overview) •
[Features](#key-features) •
[Architecture](#system-architecture) •
[AI & ML](#artificial-intelligence-and-machine-learning) •
[Installation](#installation-and-setup) •
[Testing](#testing-and-validation)

</div>


<!-- SMARTPARK CLOUD UPGRADE -->

## &#127760; Live Cloud Deployment

[![Launch SmartPark AI](https://img.shields.io/badge/Launch-SmartPark%20AI-14B8A6?style=for-the-badge)](https://smartpark-ai-u5zh.onrender.com)

![Render](https://img.shields.io/badge/Hosting-Render-46E3B7?style=for-the-badge&logo=render)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1?style=for-the-badge&logo=postgresql)
![Neon](https://img.shields.io/badge/Cloud%20Database-Neon-00E699?style=for-the-badge)
![Brevo](https://img.shields.io/badge/Email-Brevo-009B72?style=for-the-badge)
![Cloudflare](https://img.shields.io/badge/Security-Cloudflare-F38020?style=for-the-badge&logo=cloudflare)
![Gunicorn](https://img.shields.io/badge/Server-Gunicorn-499848?style=for-the-badge)

**Live Website:** https://smartpark-ai-u5zh.onrender.com

## &#127959; Cloud Architecture

```mermaid
flowchart TD
    A[Customer] --> C[SmartPark Interface]
    B[Administrator] --> C
    C --> D[Render Hosting]
    D --> E[Gunicorn and Flask]
    E --> F[(Neon PostgreSQL)]
    E --> G[Cloudflare Turnstile]
    E --> H[Brevo Email API]
    E --> I[AI and ML Engine]
    E --> J[Booking Automation]
    E --> K[OpenStreetMap]
    H --> L[Premium OTP Email]
```

## &#128640; Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript, Jinja2 |
| Backend | Python, Flask |
| Server | Gunicorn |
| Local Database | SQLite |
| Cloud Database | Neon PostgreSQL |
| Hosting | Render |
| Email | Brevo API |
| CAPTCHA | Cloudflare Turnstile |
| Machine Learning | Scikit-learn |
| Computer Vision | OpenCV |
| Version Control | Git and GitHub |

## &#128274; Security Features

- Role-based access control
- Email OTP authentication
- Cloudflare CAPTCHA
- CSRF protection
- Secure password hashing
- OTP expiry and rate limiting
- HTTPS cloud deployment
- Environment-based secret management

## &#129514; Verified Testing

| Test | Result |
|---|---|
| Database bridge tests | 5/5 Passed |
| PostgreSQL smoke test | Passed |
| Booking transition test | Passed |
| Customer login | Manually verified |
| Administrator login | Manually verified |
| Advanced analytics | Manually verified |
| Premium OTP email | Manually verified |
| Booking email mock tests | 3/3 Passed |
| Live application deployment | Successful |

Full booking notification delivery remains
subject to final end-to-end verification.

## Deployment Scope

SmartPark AI is an academic software prototype.
External parking availability is not guaranteed.
Free cloud hosting may sleep during inactivity.
Production-scale performance is not guaranteed.

---



---

<a id="overview"></a>

## 🌐 Overview

**SmartPark AI** is an intelligent software-based parking management
and automation platform developed as an academic mini project for
the Department of Artificial Intelligence and Data Science.

The system integrates geographic intelligence, parking reservations,
computer vision, automated billing, role-based authentication,
machine learning and database-driven analytics into a unified
web application.

SmartPark provides separate customer and administrator workspaces,
interactive parking visualization, digital QR parking passes,
bilingual interface labels and intelligent parking assistance.

> **Project Scope**
>
> SmartPark is a software-only academic prototype.
> Reservations and slot availability apply to locally managed
> parking inventory.
>
> External parking operators, physical barriers and charging
> hardware are not connected. Payments are simulations only.

---

## 🎯 Problem Statement

Conventional parking systems often depend on manual verification,
limited parking information, physical tickets and inefficient
billing procedures.

These challenges can lead to:

- ⏳ Increased parking search time
- 🚘 Inefficient parking space utilization
- 📝 Manual record maintenance
- 💰 Billing inconsistencies
- 🔍 Limited parking visibility
- 📊 Insufficient operational analytics

SmartPark explores how software automation, geographic data,
computer vision and machine learning can address these challenges
within a controlled prototype environment.

---

## 🎯 Project Objectives

- Automate local parking reservation and management.
- Discover geographically mapped parking facilities.
- Provide secure role-based authentication.
- Implement email OTP and CAPTCHA verification.
- Visualize parking availability through interactive layouts.
- Support multi-level parking management.
- Identify EV-designated prototype parking zones.
- Generate digital QR parking passes.
- Automate vehicle entry and exit records.
- Calculate parking charges automatically.
- Generate downloadable PDF invoices.
- Provide explainable parking recommendations.
- Analyze historical parking demand.
- Deliver administrative statistics and downloadable reports.

---

<a id="key-features"></a>

## ✨ Key Features

### 👤 Customer Workspace

| Feature | Description |
|:---|:---|
| 🏠 Smart Dashboard | Personalized parking activity overview |
| 🌍 Parking Discovery | Nationwide Indian location search |
| 📍 GPS Location | Browser-based geolocation |
| 🗺️ Interactive Maps | Leaflet and OpenStreetMap integration |
| 🅿️ Visual Parking Layout | Database-driven graphical parking slots |
| 🏢 Floor Selection | Multi-level parking inventory filters |
| ⚡ EV Parking | EV-designated local parking zone discovery |
| 📅 Smart Booking | Immediate local slot reservation |
| 🚗 My Vehicles | Saved vehicle management |
| 🎟️ Digital Parking Pass | QR-based reservation ticket |
| 🤖 Parking Assistant | Rule-based database-backed assistance |
| 🧠 Recommendations | Weighted parking location ranking |
| 🔔 Notifications | Booking updates and duration reminders |
| ⏱️ Parking Timer | Recorded parking duration tracking |
| 🧾 Automatic Billing | Parking charge calculation |
| 📄 PDF Invoice | Downloadable parking invoice |
| 💳 Payment Simulation | Demonstration-only payment workflow |
| 📜 Booking History | Previous and active parking records |
| 👤 My Profile | Personal account management |

### 👑 Administrator Workspace

| Feature | Description |
|:---|:---|
| 📊 Admin Dashboard | Centralized management interface |
| 👥 User Management | Account status and role management |
| 🛡️ Role Management | Role-based access restrictions |
| 🅿️ Parking Management | Local parking locations and slots |
| 🏢 Floor Management | Assign parking slots to building floors |
| ⚡ EV Configuration | Terminal-based EV zone designation |
| 🚧 Gate Verification | Software-based entry and exit verification |
| 📷 QR Recognition | OpenCV-based QR image decoding |
| 📈 Advanced Analytics | Local parking occupancy statistics |
| 🚘 Vehicle Distribution | Vehicle type analysis |
| 🧾 Billing Analytics | Generated prototype bill summaries |
| 📁 CSV Exports | Administrator-only aggregate reports |
| 🤖 Demand Prediction | Random Forest forecasting module |
| 🔍 Audit Logs | Recorded security and administration activity |

### 🎨 Common Interface Features

| Feature | Description |
|:---|:---|
| 🌙 Dark Mode | Futuristic midnight dashboard |
| ☀️ Light Mode | Clean alternative interface |
| 🌐 Language Switch | English and Tamil interface labels |
| 📱 Mobile Layout | Responsive navigation and page layouts |
| 💾 Saved Preferences | Browser-based theme and language settings |
| ✨ Vector Icons | Inline SVG navigation graphics |

---

## 📍 Parking Data Catalogue

SmartPark integrates mapped parking information from OpenStreetMap.

The following counts were recorded in the development database:

| 📊 Data Category | Count |
|:---|---:|
| Total Mapped Parking Locations | 1,072 |
| Named Parking Locations | 167 |
| Unnamed Parking Locations | 905 |
| District Identified | 1,072 |

### Geographic Features

- 🇮🇳 Nationwide Indian location search
- 📍 Browser geolocation
- 🗺️ Interactive map visualization
- 📌 Manual location selection
- 🏙️ Tamil Nadu district filters
- 🔎 Named parking location filtering
- 🅿️ Mapped parking discovery

The imported Tamil Nadu dataset is a recorded catalogue snapshot,
not a complete statewide inventory.

Unknown parking names, unverified prices and unavailable
external operator data are not fabricated.

OpenStreetMap contributors are credited for the underlying map data.

---
### 🗺️ Intelligent Parking Explorer

- Automatic nearby parking discovery
- Adjustable search radius from 1 to 20 km
- Vehicle and parking filters
- Interactive maps and parking details
- Smart parking recommendations
- Favourite parking locations
- Integrated parking reservations

### 🚘 Smart Parking Sessions

- Real-time parking duration tracking
- Automatic parking charge estimation
- QR-based entry and exit verification
- Active and completed session management
- Parking slot and vehicle information
- PDF invoice generation
- Responsive bilingual interface

## 🅿️ Interactive Parking Visualization

SmartPark distinguishes locally managed parking states through
an interactive graphical interface.

| Indicator | Parking State |
|:---:|:---|
| 🟢 | Available |
| 🔴 | Occupied |
| 🟡 | Reserved |
| ⚪ | Unknown |
| ⚡ | EV-designated prototype slot |

### Parking Layout Capabilities

- Select parking locations.
- Filter by building floor.
- Filter EV-designated parking.
- Display actual local slot counts.
- Select eligible slots for reservation.
- Refresh local inventory periodically.
- Display unavailable and reserved slots distinctly.

The local inventory is database-driven and is not a physical
sensor feed.

---

<a id="system-architecture"></a>

## 🏗️ System Architecture

```mermaid
flowchart TD

    A[Customer] --> C[Responsive SmartPark Frontend]

    B[Administrator] --> C

    C --> D[Flask Application]

    D --> E[Authentication and RBAC]

    D --> F[Parking Discovery]

    D --> G[Booking and Slot Management]

    D --> H[QR Verification]

    D --> I[Billing and PDF Generation]

    D --> J[Parking Assistant]

    D --> K[Recommendation Engine]

    D --> L[Machine Learning]

    D --> M[Analytics and Reports]

    F --> N[OpenStreetMap and Leaflet]

    H --> O[OpenCV]

    I --> P[ReportLab]

    E --> Q[(SQLite Database)]

    G --> Q

    H --> Q

    I --> Q

    J --> Q

    K --> Q

    L --> Q

    M --> Q
```

### 🧩 Architectural Layers

| Layer | Responsibility |
|:---|:---|
| Presentation Layer | HTML, CSS, JavaScript and responsive interfaces |
| Application Layer | Flask routes, validation and application logic |
| Authentication Layer | Password hashing, CAPTCHA, OTP and RBAC |
| Automation Layer | Reservations, entry, exit and billing |
| Intelligence Layer | Recommendations, assistant and forecasting |
| Data Layer | SQLite records and local parking catalogue |
| Geographic Layer | Location search and map visualization |

---

## 🔄 Application Workflow

```mermaid
flowchart TD

    A[Register or Login]
    --> B[Authentication Checks]

    B --> C[Email OTP Verification]

    C --> D{User Role}

    D -->|Customer| E[Customer Dashboard]

    D -->|Admin| F[Admin Dashboard]

    E --> G[Register Vehicle]

    G --> H[Find Parking]

    H --> I[Select Local Parking Slot]

    I --> J[Confirm Booking]

    J --> K[Generate QR Parking Pass]

    K --> L[Admin Entry Verification]

    L --> M[Active Parking Session]

    M --> N[Admin Exit Verification]

    N --> O[Automatic Bill Generation]

    O --> P[Payment Simulation]

    P --> Q[Download PDF Invoice]

    F --> R[User and Parking Management]

    F --> S[Analytics and Reporting]

    F --> T[Demand Prediction]
```

---

## 🚘 Parking Slot State Management

```mermaid
stateDiagram-v2

    [*] --> Available

    Available --> Reserved: Confirm Booking

    Reserved --> Available: Cancel Booking

    Reserved --> Occupied: Verify Entry

    Occupied --> Available: Verify Exit

    Available --> [*]
```

Parking slot changes are recorded in the local database.

Existing validation prevents duplicate active reservations
for the same local slot.

There is no direct control of physical parking gates.

---

<a id="artificial-intelligence-and-machine-learning"></a>

## 🧠 Artificial Intelligence and Machine Learning

SmartPark combines explainable decision-support algorithms,
computer vision, rule-based assistance and a machine learning pipeline.

---

### 📍 Intelligent Parking Recommendation

The recommendation engine evaluates eligible local parking
using geographic distance, configured parking prices
and compatible local slot availability.

| Parameter | Weight |
|:---|---:|
| 📍 Geographic Distance | 45% |
| 🅿️ Local Slot Availability | 35% |
| 💰 Configured Parking Price | 20% |
| **Total** | **100%** |

### Recommendation Process

```mermaid
flowchart LR

    A[Selected Location]

    --> B[Haversine Distance]

    B --> C[Availability Check]

    C --> D[Vehicle and Budget Filters]

    D --> E[Weighted Ranking]

    E --> F[Parking Recommendations]
```

The algorithm uses the Haversine formula to calculate
straight-line geographic distances.

The recommendation score is explainable and rule-based,
not a machine learning probability.

---

### 🤖 Machine Learning Demand Prediction

SmartPark includes a parking demand forecasting pipeline
using Random Forest Regression.

| Component | Description |
|:---|:---|
| Algorithm | Random Forest Regressor |
| Library | Scikit-learn |
| Training Data | Confirmed historical local vehicle entries |
| Input Features | Hour, weekday and weekend indicators |
| Output | Predicted hourly parking entry count |
| Evaluation | Mean Absolute Error |
| Validation | Chronological train-test split |

#### Machine Learning Pipeline

```mermaid
flowchart LR

    A[Historical Entry Records]

    --> B[Data Validation]

    B --> C[Feature Engineering]

    C --> D[Chronological Data Split]

    D --> E[Random Forest Training]

    E --> F[Model Evaluation]

    F --> G[Hourly Demand Prediction]

    G --> H[Admin Forecast Dashboard]
```

The model requires sufficient confirmed historical observations
before producing a forecast.

If the available dataset is insufficient, SmartPark displays
a training-data unavailable state rather than fabricated predictions.

No production forecasting accuracy is claimed.

---

### 🤖 SmartPark Intelligent Assistant

The built-in assistant allows customers to interact with
parking functionality using predefined question categories.

#### Supported Requests

- Available parking slots
- EV-designated parking availability
- Personal booking records
- Nearby parking recommendations
- Reservation guidance
- QR ticket guidance
- Billing and invoice help

```mermaid
flowchart LR

    A[User Question]

    --> B[Rule-Based Intent Detection]

    B --> C[Authorized Database Query]

    C --> D[Parking Information]

    D --> E[Assistant Response]
```

The assistant uses predefined intent rules and SQLite queries.
It is not an external LLM-powered chatbot.

---

### 📷 Computer Vision

SmartPark uses OpenCV for QR image recognition.

The QR verification module validates a booking reference
and supports local vehicle entry and exit workflows.

This demonstrates software-based verification without
requiring a physical gate or dedicated camera hardware.

---

## 🔐 Authentication and Access Control

SmartPark implements multiple account protection mechanisms:

- 🔑 Password hashing
- 📧 Email OTP verification
- 🤖 CAPTCHA validation
- 🛡️ Role-Based Access Control
- 🔒 Protected sessions
- 🚫 Unauthorized access restrictions
- 🔐 CSRF protection for applicable forms
- 👤 Account-specific booking and vehicle records

### Role-Based Access Matrix

| Module | Customer | Administrator |
|:---|:---:|:---:|
| Parking Discovery | ✅ | ✅ |
| Personal Vehicle Management | ✅ | ❌ |
| Create Parking Reservation | ✅ | ❌ |
| My Booking History | ✅ | ❌ |
| Smart Recommendations | ✅ | ❌ |
| Parking Assistant | ✅ | ❌ |
| Customer Notification Center | ✅ | ❌ |
| Manage Users | ❌ | ✅ |
| Manage Parking Inventory | ❌ | ✅ |
| Manage Parking Floors | ❌ | ✅ |
| Verify Vehicle Entry and Exit | ❌ | ✅ |
| Administrative Analytics | ❌ | ✅ |
| ML Demand Analysis | ❌ | ✅ |
| Export Administrative Reports | ❌ | ✅ |
| Theme and Language Preferences | ✅ | ✅ |
| Responsive Navigation | ✅ | ✅ |

Authentication requires correctly configured local services.

The prototype has not undergone an independent production security audit.

---

## 🎨 User Interface Design

### 🌌 Midnight Aurora Design System

SmartPark uses a futuristic visual design inspired by
modern digital transportation control centers.

| Color | Hex Code |
|:---|:---|
| 🌑 Midnight Background | `#0B1220` |
| 🖥️ Dashboard Surface | `#142235` |
| 💠 Neon Cyan | `#55EAD8` |
| 🟣 Aurora Violet | `#A58CFF` |
| 🟢 Available State | `#45E6A5` |
| 🔴 Occupied State | `#FF657D` |
| 🟡 Reserved State | `#F5C75C` |

### Interface Highlights

- Futuristic dashboard cards
- Professional SVG navigation icons
- Dark and light mode switching
- Browser-based preference persistence
- English and Tamil interface labels
- Responsive mobile sidebar
- Interactive parking visualization
- Intelligent assistant interface
- Premium QR ticket presentation
- Printable parking pass
- Graphical administrative analytics

The bilingual interface translates configured labels,
not all dynamic data or mapped location names.

---

## 📊 Administration and Reports

The administrator workspace provides database-backed analytics.

| Report | Information |
|:---|:---|
| Parking Occupancy | Available, occupied and reserved slots |
| Booking Distribution | Counts by recorded reservation status |
| Vehicle Distribution | Recorded parking session vehicle types |
| Billing Summary | Generated prototype bills by session status |
| Location Statistics | Locally managed parking occupancy |

### 📁 CSV Export

Administrator-only CSV reports include:

- Parking occupancy summary
- Booking status summary
- Prototype billing summary

The exports contain aggregate data rather than customer emails,
passwords, registration numbers or private booking QR references.

> Generated bills and simulated payment records do not represent
> actual collected business revenue.

---

## 🛠️ Technology Stack

<div align="center">

| Layer | Technologies |
|:---|:---|
| 🎨 Frontend | HTML5, CSS3, JavaScript |
| ⚙️ Backend | Python, Flask |
| 🗄️ Database | SQLite |
| 🌍 Maps | Leaflet, OpenStreetMap |
| 📍 Geolocation | Browser Geolocation API |
| 🔐 Authentication | Email OTP, CAPTCHA, RBAC |
| 📷 Computer Vision | OpenCV |
| 🎟️ QR Generation | Python qrcode |
| 🧠 Recommendations | Haversine, weighted ranking |
| 🤖 Machine Learning | Scikit-learn |
| 📊 Data Processing | NumPy |
| 📄 PDF Generation | ReportLab |
| 📁 Reports | Python CSV |
| 🌐 Language | Dictionary-based English and Tamil |
| 💾 Preferences | Browser Local Storage |
| 💳 Payments | Local payment simulation |
| 🧪 Testing | Python unittest |
| 💻 Development | Visual Studio Code |
| 🌐 Version Control | Git and GitHub |

</div>

---

## 📂 Project Structure

```text
SmartPark-AI/
│
├── app.py
├── auth.py
├── admin_panel.py
├── parking_admin.py
├── parking_catalog.py
├── import_tamilnadu.py
├── improve_locations.py
│
├── booking.py
├── booking_qr.py
├── gate_control.py
├── booking_billing.py
├── vehicles.py
│
├── recommendation.py
├── demand_prediction.py
├── parking_assistant.py
│
├── parking_layout.py
├── floor_admin.py
├── manage_parking_floors.py
├── manage_ev_zones.py
├── notifications.py
│
├── advanced_analytics.py
├── analytics_export.py
│
├── test_final.py
├── test_upgrade.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── index.html
│   ├── auth.html
│   ├── otp.html
│   ├── admin.html
│   ├── parking_admin.html
│   ├── parking_catalog.html
│   ├── bookings.html
│   ├── booking_ticket.html
│   ├── gate_control.html
│   ├── vehicles.html
│   ├── recommendations.html
│   ├── demand_prediction.html
│   ├── floor_admin.html
│   ├── notifications.html
│   ├── parking_assistant.html
│   └── advanced_analytics.html
│
└── static/
    ├── style.css
    ├── app.js
    ├── recommendations.js
    ├── premium.css
    ├── premium.js
    ├── sidebar-icons.js
    ├── admin-sidebar-icons.js
    ├── parking-layout.js
    ├── parking-layout.css
    ├── floor-admin.css
    ├── notifications.css
    ├── theme.js
    ├── theme.css
    ├── theme-contrast.js
    ├── language.js
    ├── language.css
    ├── assistant.css
    ├── ticket-premium.js
    ├── ticket-premium.css
    ├── advanced-analytics.css
    ├── mobile.js
    └── mobile.css
```

Private databases, environment files, credentials, backup files
and virtual environments are intentionally excluded.

---

<a id="installation-and-setup"></a>

## 🚀 Installation and Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/liju70104/SmartPark-AI.git
cd SmartPark-AI
```

Private repositories require authorized access.

### 2️⃣ Create a Virtual Environment

```powershell
python -m venv venv
```

### 3️⃣ Activate the Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4️⃣ Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 5️⃣ Configure the Local Application

The project requires an initialized local database and
authorized authentication configuration.

Configure the required email and CAPTCHA environment
variables privately.

Example configuration field names:

```text
SMTP_HOST
SMTP_PORT
SMTP_EMAIL
SMTP_PASSWORD
TURNSTILE_SITE_KEY
TURNSTILE_SECRET_KEY
TURNSTILE_HOSTNAME
```

Never commit their private values to GitHub.

For a fresh setup:

1. Initialize the application database.
2. Import mapped parking records.
3. Run district enrichment with the required boundary data.
4. Create an authorized administrator account.
5. Add locally managed prototype parking locations and slots.
6. Apply the floor and EV database configuration from the
   development setup before using the upgraded visualization.

The published source repository does not include the original
development database or a fully packaged fresh-install dataset.

### 6️⃣ Run the Application

```powershell
python app.py
```

### 7️⃣ Open the Website

```text
http://127.0.0.1:5000
```

The Flask development server is intended for local demonstration,
not direct public production hosting.

---

## 🖥️ Application Pages

### 👤 Customer Pages

| Page | Route |
|:---|:---|
| 🏠 Dashboard | `/` |
| 🔐 Login | `/login` |
| 📝 Registration | `/register` |
| 🅿️ Parking Catalogue | `/parking-catalog` |
| 📅 My Bookings | `/bookings` |
| 🚗 My Vehicles | `/my-vehicles` |
| 🧠 Recommendations | `/recommendations` |
| 🤖 Parking Assistant | `/parking-assistant` |
| 🔔 Notifications | `/notifications` |

### 👑 Admin Pages

| Page | Route |
|:---|:---|
| 🔐 Admin Login | `/admin/login` |
| 📊 Admin Dashboard | `/admin/dashboard` |
| 🅿️ Parking Management | `/admin/parking` |
| 🏢 Floor Management | `/admin/parking-floors` |
| 🚧 Gate Verification | `/admin/gate` |
| 🤖 Demand Forecast | `/admin/demand` |
| 📈 Advanced Analytics | `/admin/advanced-analytics` |
| 📁 Reports | `/admin/reports/export/<report>` |

---

<a id="testing-and-validation"></a>

## 🧪 Testing and Validation

### Run the Original Test Suite

```powershell
python test_final.py
```

The earlier development test run reported:

```text
Ran 8 tests in 0.412s

OK
```

### Run the Latest Upgrade Test Suite

```powershell
python test_upgrade.py
```

### Latest Recorded Results

| Test | Result |
|:---|:---:|
| Route Registration | ✅ Passed |
| Unauthenticated Access Checks | ✅ Passed |
| Database Integrity | ✅ Passed |
| Database Table Validation | ✅ Passed |
| Floor and EV Configuration | ✅ Passed |
| Slot Status Validation | ✅ Passed |
| Booking Consistency | ✅ Passed |
| Duplicate Active Slot Reservations | ✅ Passed |
| EV Configuration Validation | ✅ Passed |
| Static File Availability | ✅ Passed |
| Template Compilation | ✅ Passed |
| Login Page Availability | ✅ Passed |

<div align="center">

![Passed](https://img.shields.io/badge/Passed-12-brightgreen?style=for-the-badge)
![Failed](https://img.shields.io/badge/Failed-0-success?style=for-the-badge)
![Execution](https://img.shields.io/badge/Execution-0.346s-blue?style=for-the-badge)

</div>

```text
----------------------------------------------------------------------
Ran 12 tests in 0.346s

OK
```

These results were recorded in the initialized local development
environment.

The checks validate selected application components and existing
database consistency. Complete authenticated booking journeys,
email delivery, browser compatibility and security behavior
require additional manual verification.

---

## 🎬 Project Demonstration

Recommended demonstration sequence:

1. 🔐 Log in using the customer account.
2. 📍 Discover mapped parking locations.
3. 🚘 Select or register a demonstration vehicle.
4. 🅿️ View the local graphical parking inventory.
5. 🏢 Filter slots by floor or EV designation.
6. 📅 Reserve an eligible parking slot.
7. 🎟️ Generate the QR Parking Pass.
8. 👑 Log in to the administrator workspace.
9. 📷 Verify the booking and vehicle entry.
10. ⏱️ Monitor the parking session.
11. 🚧 Verify vehicle exit.
12. 🧾 Generate the parking bill.
13. 💳 Demonstrate simulated payment.
14. 📄 Download the PDF invoice.
15. 📊 Review administrative analytics.
16. 📁 Export aggregate CSV reports.

Use locally configured demonstration inventory rather than
claiming a reservation has been made with an external operator.

---

## 🏆 Project Highlights

<div align="center">

| Metric | Recorded Result |
|:---|:---:|
| 🗺️ Imported Parking Records | 1,072 |
| 📍 Named Parking Records | 167 |
| 🧪 Latest Upgrade Tests Passed | 12 / 12 |
| ⚡ Latest Test Execution | 0.346 Seconds |
| 🌓 Interface Themes | 2 |
| 🌐 Supported Label Languages | 2 |
| 🛡️ Primary Workspaces | Customer and Admin |
| 📁 Aggregate CSV Report Types | 3 |

</div>
---

## 📸 Application Screenshots

### 🔐 Secure Authentication

![Login Page](docs/screenshots/login.png)

### 👤 Customer Dashboard

![Customer Dashboard](docs/screenshots/customer-dashboard.png)

### 🗺️ Interactive Parking Discovery

![Parking Maps](docs/screenshots/parking-map.png)

### 🅿️ Smart Parking Visualization

![Parking Layout](docs/screenshots/parking-layout.png)

### 🤖 Intelligent Parking Assistant

![Parking Assistant](docs/screenshots/parking-assistant.png)

### 🛡️ Administrator Dashboard

![Admin Dashboard](docs/screenshots/admin-dashboard.png)

### 🏢 Multi-Level Parking Management

![Floor Management](docs/screenshots/floor-management.png)

### 📊 Advanced Analytics

![Advanced Analytics](docs/screenshots/analytics.png)

### 🌓 Light Mode

![Light Mode](docs/screenshots/light-mode.png)

### 🌐 Tamil Language Interface

![Tamil Interface](docs/screenshots/tamil-interface.png)

> Screenshots captured from the SmartPark local software prototype.

---

## 🌟 Advantages

- Reduced dependence on manual parking records.
- Centralized reservation and vehicle management.
- Interactive local parking visibility.
- Automated parking charge calculation.
- Software-based gate verification.
- Digital QR parking passes.
- Explainable parking recommendation logic.
- Administrative performance insights.
- Accessible theme and language preferences.
- Hardware-independent academic prototype.

---

## ⚠️ Current Limitations

- External parking operators are not connected.
- Real-world parking occupancy is unavailable without operator feeds.
- Reservations apply only to locally managed inventory.
- Payments are simulations, not actual transactions.
- Physical parking barriers and IoT sensors are not connected.
- EV zones are prototype designations, not verified charging services.
- EV-only booking enforcement requires further work.
- EV zone assignment is currently terminal-based.
- Parking Assistant responses are rule-based.
- Email and background push notifications are not implemented.
- Demand prediction requires sufficient historical records.
- Advance booking and automatic reservation expiry remain pending.
- Tamil translation covers configured interface labels only.
- Fresh installations require database and environment setup.
- Production deployment requires further validation and hardening.

---

## 🔮 Future Enhancements

- 🛰️ Authorized parking operator API integration
- 📡 IoT-based parking occupancy monitoring
- 🚘 Automatic number plate recognition
- 📸 Live camera QR scanning
- ⚡ Real EV charging station integration
- 🏢 Three-dimensional parking visualization
- 📅 Advance reservation scheduling
- ⏳ Automatic reservation expiry
- 🤖 Advanced conversational parking assistance
- 📈 Validated predictive parking analytics
- 🌐 Expanded multilingual support
- 📱 Dedicated mobile application
- ☁️ Secure production cloud deployment

---

## 🔒 Security and Privacy

The repository intentionally excludes:

- `.env` files
- SMTP authentication secrets
- CAPTCHA secret keys
- Session-signing secrets
- Real payment credentials
- Private SQLite databases
- Personal authentication records
- Private parking tickets
- Customer booking information
- Local backup files
- Virtual environments

Never commit passwords, OTP values, private API keys or customer
data to a public repository.

Only authorized local demonstration configurations should be used.

---

## 🙏 Acknowledgements

- [Python](https://www.python.org/)
- [Flask](https://flask.palletsprojects.com/)
- [SQLite](https://www.sqlite.org/)
- [OpenStreetMap](https://www.openstreetmap.org/)
- [Leaflet](https://leafletjs.com/)
- [OpenCV](https://opencv.org/)
- [Scikit-learn](https://scikit-learn.org/)
- [geoBoundaries](https://www.geoboundaries.org/)

OpenStreetMap data is credited to its contributors and remains
subject to applicable Open Database License attribution requirements.

---

<div align="center">

# 🎓 Academic Mini Project

### Department of Artificial Intelligence and Data Science

Developed to explore the integration of intelligent software
automation, geographic intelligence, computer vision,
database management and machine learning.

---

# 🅿️ SmartPark AI

### **Parking. Reimagined.**

**Transforming Parking Challenges into Intelligent Digital Solutions.**

---

![Made With Python](https://img.shields.io/badge/Made_With-Python-3776AB?style=for-the-badge&logo=python)
![Academic Project](https://img.shields.io/badge/Academic-Mini_Project-7C3AED?style=for-the-badge)
![Software Automation](https://img.shields.io/badge/Intelligent-Software_Automation-14B8A6?style=for-the-badge)

### ⭐ If you find this project interesting, consider starring the repository!

![Thank You](https://img.shields.io/badge/Thank_You-For_Visiting-14B8A6?style=for-the-badge)

</div>