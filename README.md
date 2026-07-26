# Blood Donation Services

[![Live Demo](https://img.shields.io/badge/Live%20Demo-bloodservices.onrender.com-brightgreen?style=for-the-badge&logo=render)](https://bloodservices.onrender.com/)
[![Database](https://img.shields.io/badge/Database-Neon%20PostgreSQL-blue?style=for-the-badge&logo=postgresql)](https://neon.tech/)
[![Framework](https://img.shields.io/badge/Framework-Flask-black?style=for-the-badge&logo=flask)](https://flask.palletsprojects.com/)

**Blood Donation Services** is a full-stack web application designed to connect blood donors with individuals and hospitals in urgent need of blood donations. The platform features end-to-end field encryption for user privacy, real-time blood request fulfillment tracking, donor directory search, campaign management, and a comprehensive administration dashboard.

Live Application: [https://bloodservices.onrender.com/](https://bloodservices.onrender.com/)

---

## Features Overview

### User Management and Security
* **User Registration & Login**: Secure account registration with input validations (duplicate checks for username, email, NID, and contact).
* **Field-Level Encryption**: Personal identifiable information (PII)—including real names, contact numbers, email addresses, NID, gender, age, and location details—is encrypted using `cryptography.fernet` before reaching the database.
* **Password Hashing**: Passwords are securely hashed using `bcrypt` / `werkzeug.security`.
* **Profile Management**: Users can view profile details, update credentials, change passwords, or delete their accounts.

### Blood Requests and Donor Matching
* **Post Urgent Blood Requests**: Submit urgent blood requests detailing patient name, required blood group, quantity (number of bags needed), hospital unit, required date, location, contact, and medical urgency notes.
* **Real-Time Fulfillment Tracking**: Donors can respond directly to active requests and pledge 1 to 2 bags of blood. The system automatically decrements remaining required quantities and tracks donor responses.
* **Interactive Donor Directory**: Search and view registered blood donors filtered by blood group, city, and police station area.
* **Donor Registration**: Users can opt-in to become active blood donors with records of previous donation dates and approving hospitals.

### Hospitals and Community Campaigns
* **Trusted Partner Hospitals**: Directory of verified partner hospitals with hotline numbers, contact email addresses, and location details.
* **Blood Donation Campaigns**: Public showcase of upcoming and ongoing blood donation drives, including venues, start dates, and end dates.
* **Community Safety & Reporting**: Members can report suspicious accounts or issues directly to platform administrators.

### Admin Dashboard (/login)
* **System Overview & Statistics**: Real-time counters for total registered users, active donors, and partner hospitals.
* **User & Donor Moderation**: View and manage registered users and donors with administrative delete privileges.
* **Blood Request Oversight**: Monitor all submitted blood requests and remove fulfilled or invalid posts.
* **Campaign & Hospital Management**: Add or remove trusted partner hospitals and schedule public blood donation campaigns.
* **Report Auditing**: View member reports with decrypted contact details for investigation.

---

## Technology Stack

* **Backend**: Python 3, Flask, Gunicorn
* **Database**: Neon Serverless PostgreSQL (`psycopg2-binary`) with local SQLite fallback
* **Security & Cryptography**: Cryptography (`Fernet`), Bcrypt (`werkzeug.security`), Python-Dotenv
* **Hosting / Deployment**: Render (`render.yaml`)

---

## Local Installation and Setup

### 1. Clone the Repository
```bash
git clone https://github.com/Naser-Al-Noman/bloodservices.git
cd bloodservices
```

### 2. Create and Activate Virtual Environment
```bash
python -m venv env

# On Windows:
env\Scripts\activate

# On macOS/Linux:
source env/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r BA/requirements.txt
```

### 4. Set Environment Variables
Create a `.env` file in the project root:

```env
# Dynamic Fernet Encryption Key
FERNET_KEY=your_fernet_key_here

# Neon PostgreSQL Database Connection String
DATABASE_URL=postgresql://<user>:<password>@<ep-hostname>.neon.tech/<dbname>?sslmode=require
```

> **Note**: If `DATABASE_URL` is omitted, the application will default to using local SQLite (`BA/zDB.sqlite3`).

### 5. Run the Local Development Server
```bash
python BA/app.py
```

Access the application in your browser at `http://127.0.0.1:5000`.

---

## Helper Utilities

### Create an Admin Account
Run the included CLI script to generate a new administrator account:
```bash
python BA/scripts/create_admin.py <username> <email> <password>
```

### Migrate Local SQLite Data to Neon DB
To transfer existing local SQLite records to your Neon PostgreSQL instance:
```bash
python BA/scripts/migrate_to_neon.py
```
