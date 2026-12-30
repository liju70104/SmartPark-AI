<div align="center">

# 🅿️ SmartPark AI

### 🚀 AI-Enabled Smart Parking Management & Automation System

**Find Parking • Reserve Smarter • Automate Everything**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-Frontend-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer_Vision-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![Scikit Learn](https://img.shields.io/badge/Scikit_Learn-Machine_Learning-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![OpenStreetMap](https://img.shields.io/badge/OpenStreetMap-Mapping-7EBC6F?style=for-the-badge&logo=openstreetmap&logoColor=white)

![Status](https://img.shields.io/badge/Status-Software_Prototype-14B8A6?style=flat-square)
![Tests](https://img.shields.io/badge/Local_Tests-8_Passed-success?style=flat-square)
![Modules](https://img.shields.io/badge/Flask_Routes-38-blue?style=flat-square)
![Payment](https://img.shields.io/badge/Payments-Simulation_Only-orange?style=flat-square)

---

### 🌍 Intelligent Parking. Seamless Automation. Smarter Cities.

[Overview](#-overview) •
[Features](#-key-features) •
[Architecture](#-system-architecture) •
[AI & ML](#-artificial-intelligence-and-machine-learning) •
[Installation](#-installation-and-setup) •
[Testing](#-testing-and-validation)

</div>

---

## 🌐 Overview

**SmartPark AI** is an intelligent, software-based parking management
and automation system developed for the Artificial Intelligence
and Data Science (AI & DS) department.

The platform integrates geographic intelligence, digital parking
reservations, QR-based vehicle verification, automatic billing,
role-based authentication, intelligent recommendations and machine
learning analytics into a unified futuristic web application.

SmartPark aims to transform conventional parking management into
an efficient, automated and data-driven digital experience.

> **Project Scope:** SmartPark is an academic software prototype.
> Parking reservations and availability are managed locally.
> External parking operators and physical parking barriers
> are not connected. Payment functions are simulations only.

---

## 🎯 Project Objectives

- Automate parking reservation and management.
- Identify nearby mapped parking facilities.
- Reduce manual parking administration.
- Provide role-based customer and administrator access.
- Implement email OTP and CAPTCHA-based authentication.
- Generate digital parking tickets using QR codes.
- Automate vehicle entry and exit records.
- Calculate parking charges automatically.
- Generate downloadable PDF invoices.
- Provide intelligent parking recommendations.
- Analyze historical parking demand using machine learning.

---

## ✨ Key Features

| Module | Description |
|:---|:---|
| 🔐 Secure Authentication | Password login, email OTP and CAPTCHA |
| 🛡️ RBAC | Role-Based Access Control |
| 👤 User Profile | Personalized customer workspace |
| 👑 Admin Dashboard | User and parking management |
| 🌍 Parking Discovery | India-wide location search |
| 📍 GPS Detection | Browser-based location identification |
| 🗺️ Interactive Maps | Leaflet and OpenStreetMap |
| 🅿️ Parking Slots | Locally managed slot availability |
| 📅 Smart Booking | Automated local slot reservation |
| 🚗 My Vehicles | Saved vehicle management |
| 🎟️ Digital Ticket | Unique QR parking pass |
| 📷 QR Verification | OpenCV-based QR image detection |
| 🚧 Gate Control | Software-based entry and exit verification |
| ⏱️ Parking Timer | Automatic duration tracking |
| 🧾 Smart Billing | Automatic parking fee calculation |
| 📄 PDF Invoice | Downloadable parking invoice |
| 💳 Payment Simulation | Simulated UPI and card payments |
| 📊 Analytics | Parking session analysis |
| 🧠 Smart Recommendation | Explainable weighted parking ranking |
| 🤖 Machine Learning | Random Forest demand prediction pipeline |
| 🎨 Premium UI | Responsive futuristic dark dashboard |

---

## 📍 Parking Data Catalogue

SmartPark uses imported OpenStreetMap parking information.

The following counts were recorded in the development database:

| 📊 Data Category | Count |
|:---|---:|
| Total Mapped Parking Locations | 1,072 |
| Named Parking Locations | 167 |
| Unnamed Parking Locations | 905 |
| District Identified | 1,072 |

These records represent the imported Tamil Nadu catalogue,
not a complete statewide inventory.

Unknown parking names, external operator availability and
unverified prices are not fabricated.

---

## 🏗️ System Architecture

```mermaid
flowchart TD

    A[👤 Customer] --> C[SmartPark Frontend]
    B[👑 Administrator] --> C

    C --> D[Flask Backend]

    D --> E[Authentication and RBAC]
    D --> F[Parking Management]
    D --> G[Booking Automation]
    D --> H[QR Verification]
    D --> I[Billing System]
    D --> J[Artificial Intelligence]
    D --> K[Machine Learning]

    F --> L[OpenStreetMap]
    H --> M[OpenCV]
    I --> N[ReportLab PDF]
    K --> O[Random Forest Regression]

    E --> P[(SQLite Database)]
    F --> P
    G --> P
    H --> P
    I --> P
    J --> P
    K --> P
```

---

## 🔄 Application Workflow

```mermaid
flowchart TD

    A[Register or Login]
    --> B[CAPTCHA Verification]

    B --> C[Email OTP Verification]
    C --> D[Customer Dashboard]
    D --> E[Register Vehicle]
    E --> F[Find Parking]
    F --> G[Select Local Parking Slot]
    G --> H[Confirm Booking]
    H --> I[Generate QR Ticket]
    I --> J[Admin Entry Verification]
    J --> K[Start Parking Session]
    K --> L[Admin Exit Verification]
    L --> M[Automatic Bill Generation]
    M --> N[Payment Simulation]
    N --> O[Download PDF Invoice]
    O --> P[Parking History and Analytics]
```

---

## 🧠 Artificial Intelligence and Machine Learning

### 📍 Intelligent Parking Recommendation

SmartPark uses the Haversine distance formula and a weighted
decision-support algorithm to recommend eligible local parking.

| Parameter | Weight |
|:---|---:|
| 📍 Geographic Distance | 45% |
| 🅿️ Local Slot Availability | 35% |
| 💰 Parking Price | 20% |
| **Total** | **100%** |

The system ranks parking locations based on:

- Distance from the selected location.
- Available compatible parking slots.
- Customer budget.
- Vehicle type.
- Locally configured parking rates.

The recommendation engine is explainable and rule-based.
Its score is not a machine learning probability.

---

### 🤖 Machine Learning Demand Prediction

The forecasting module uses:

**Random Forest Regressor**

| Component | Description |
|:---|:---|
| Algorithm | Random Forest Regression |
| Library | Scikit-learn |
| Training Data | Recorded QR parking entry history |
| Input Features | Hour, weekday and weekend |
| Output | Predicted hourly local entry count |
| Evaluation | Mean Absolute Error (MAE) |
| Validation | Chronological train/test split |

#### ML Pipeline

```mermaid
flowchart LR

    A[Historical Parking Data]
    --> B[Data Preprocessing]

    B --> C[Feature Engineering]
    C --> D[Train Test Split]
    D --> E[Random Forest Regression]
    E --> F[Model Evaluation]
    F --> G[Hourly Demand Prediction]
    G --> H[Admin ML Dashboard]
```

Prediction requires sufficient confirmed historical observations.
If the dataset is insufficient, SmartPark displays an appropriate
unavailable state instead of generating fabricated predictions.

---

## 🔐 Authentication and Access Control

SmartPark implements:

- 🔑 Password hashing.
- 📧 Email OTP verification.
- 🤖 CAPTCHA verification.
- 🛡️ Role-Based Access Control.
- 🔒 Protected sessions.
- 🚫 Unauthorized access restrictions.
- 👑 Separate administrator workspace.

### User Roles

| Feature | Customer | Admin |
|:---|:---:|:---:|
| Parking Discovery | ✅ | ✅ |
| Reserve Parking | ✅ | ❌ |
| Manage Saved Vehicles | ✅ | ❌ |
| Personal Booking History | ✅ | ❌ |
| Manage Users | ❌ | ✅ |
| Manage Parking Slots | ❌ | ✅ |
| Verify Entry and Exit | ❌ | ✅ |
| ML Demand Analysis | ❌ | ✅ |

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
| 🧠 Recommendation | Haversine, Weighted Ranking |
| 🤖 Machine Learning | Scikit-learn |
| 📊 Data Processing | NumPy |
| 📄 PDF Generation | ReportLab |
| 💳 Payments | Local Payment Simulation |
| 💻 Development | Visual Studio Code |
| 🌐 Version Control | Git & GitHub |

</div>

---

## 📂 Project Structure

```text
SmartPark-AI/
│
├── 📄 app.py
├── 📄 auth.py
├── 📄 admin_panel.py
├── 📄 parking_admin.py
├── 📄 parking_catalog.py
├── 📄 import_tamilnadu.py
├── 📄 improve_locations.py
├── 📄 booking.py
├── 📄 booking_qr.py
├── 📄 gate_control.py
├── 📄 booking_billing.py
├── 📄 vehicles.py
├── 📄 recommendation.py
├── 📄 demand_prediction.py
├── 📄 test_final.py
├── 📄 requirements.txt
├── 📄 README.md
├── 📄 .gitignore
│
├── 📁 templates/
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
│   └── demand_prediction.html
│
└── 📁 static/
    ├── style.css
    ├── app.js
    ├── recommendations.js
    ├── premium.css
    └── premium.js
```

---

## 🚀 Installation and Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/liju70104/SmartPark-AI.git
```

```bash
cd SmartPark-AI
```

Private repositories require authorized access.

### 2️⃣ Create Virtual Environment

```powershell
python -m venv venv
```

### 3️⃣ Activate Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

### 4️⃣ Install Required Packages

```powershell
python -m pip install -r requirements.txt
```

### 5️⃣ Configure Local Environment

Configure the required email and CAPTCHA environment variables
locally using authorized project configuration.

The private database, passwords, API secrets and authentication
credentials are intentionally excluded from GitHub.

For a fresh installation, initialize the database and execute the
parking catalogue import and district-processing scripts with their
required source data.

Create locally managed prototype parking slots using an authorized
administrator account.

### 6️⃣ Run Application

```powershell
python app.py
```

### 7️⃣ Open Browser

```text
http://127.0.0.1:5000
```

---

## 🖥️ Application Pages

| Page | Route |
|:---|:---|
| 🏠 Dashboard | `/` |
| 🔐 Login | `/login` |
| 📝 Register | `/register` |
| 🅿️ Parking Catalogue | `/parking-catalog` |
| 📅 My Bookings | `/bookings` |
| 🚗 My Vehicles | `/my-vehicles` |
| 🧠 Smart Recommendations | `/recommendations` |
| 👑 Admin Login | `/admin/login` |
| 📊 Admin Dashboard | `/admin/dashboard` |
| ⚙️ Parking Management | `/admin/parking` |
| 🎟️ Gate Control | `/admin/gate` |
| 🤖 ML Demand Prediction | `/admin/demand` |

---

## 🧪 Testing and Validation

Run the automated test suite:

```powershell
python test_final.py
```

### Recorded Development Test Results

| Test Case | Result |
|:---|:---:|
| Database Integrity | ✅ Passed |
| Booking Slot Consistency | ✅ Passed |
| Duplicate Reservation Check | ✅ Passed |
| Haversine Distance Algorithm | ✅ Passed |
| Machine Learning Features | ✅ Passed |
| Automatic Billing | ✅ Passed |
| Flask Route Registration | ✅ Passed |
| Unauthenticated Access Protection | ✅ Passed |

```text
Ran 8 tests in 0.412s

OK
```

<div align="center">

![Passed](https://img.shields.io/badge/Passed-8-brightgreen?style=for-the-badge)
![Failed](https://img.shields.io/badge/Failed-0-success?style=for-the-badge)

</div>

These results represent the reported local automated test run,
not a production security certification.

---

## 🎨 User Interface Design

SmartPark features a premium futuristic interface inspired by
a modern digital parking control center.

### Midnight Aurora Theme

| Color | Hex Code |
|:---|:---|
| 🌑 Midnight Background | `#0B1220` |
| 🖥️ Dashboard Surface | `#142235` |
| 💠 Neon Cyan | `#55EAD8` |
| 🟣 Aurora Violet | `#A58CFF` |

UI features include:

- Responsive layouts.
- Premium dashboard cards.
- Glass-effect navigation.
- Interactive parking maps.
- Digital QR parking passes.
- Analytics and forecasting dashboards.
- Smooth transitions and hover effects.

---

## 🏆 Advantages

- Reduced manual parking administration.
- Centralized booking and vehicle management.
- Automated fee calculation.
- Digital parking records.
- Role-based access restrictions.
- Explainable parking recommendations.
- Data-driven parking insights.
- Hardware-independent software prototype.

---

## ⚠️ Current Limitations

- External parking operators are not connected.
- Real-world slot availability is unavailable without operator data.
- Reservations apply only to locally managed prototype slots.
- Payments are simulated.
- Physical gate automation is not connected.
- Machine learning forecasting requires sufficient historical data.
- Advanced reservation scheduling and automatic expiry remain pending.
- Public production deployment requires additional work.

---

## 🔮 Future Enhancements

- 🛰️ Authorized real-time parking operator integration
- 🚘 Automatic number plate recognition
- 📸 Live camera QR scanning
- ⚡ EV charging slot management
- 🅿️ Multi-level parking visualization
- 📅 Advance booking and expiry automation
- 📱 Dedicated mobile application
- 🌍 Multi-language support
- 📈 Advanced predictive analytics
- ☁️ Production cloud deployment

---

## 🔒 Security and Privacy

Sensitive information is excluded from this repository:

- Environment variables
- SMTP passwords
- API secret keys
- Session-signing keys
- Private SQLite databases
- Authentication records
- Virtual environments

Never upload real payment credentials, authentication secrets
or private customer information.

---

## 🙏 Acknowledgements

- [Python](https://www.python.org/)
- [Flask](https://flask.palletsprojects.com/)
- [OpenStreetMap](https://www.openstreetmap.org/)
- [Leaflet](https://leafletjs.com/)
- [OpenCV](https://opencv.org/)
- [Scikit-learn](https://scikit-learn.org/)
- [geoBoundaries](https://www.geoboundaries.org/)

OpenStreetMap data is credited to its contributors and is
subject to applicable ODbL attribution requirements.

---

<div align="center">

# 🎓 Academic Mini Project

### Department of Artificial Intelligence and Data Science

**Developed to explore intelligent software automation,
computer vision, geographic intelligence and machine learning.**

---

### 🅿️ SmartPark AI

**Turning Parking Challenges into Intelligent Software Solutions.**

### ⭐ If you find this project interesting, consider starring the repository!

![Thank You](https://img.shields.io/badge/Thank_You-For_Visiting-14B8A6?style=for-the-badge)

</div>