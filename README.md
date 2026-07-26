# Blood Donation Services

Blood Donation Services is a web application built with **Flask** and **Neon Serverless PostgreSQL** (with local **SQLite** support). It allows users to manage their profiles, post blood donation requests, browse donors filtered by blood group and area, and view ongoing blood donation campaigns.

---

## 🔒 Security & Data Privacy

* **Field-Level Encryption**: Sensitive user PII (names, contact numbers, email addresses, NIDs, etc.) is encrypted before storage using symmetric `cryptography.fernet` encryption.
* **Password Hashing**: Passwords are securely hashed and salted using `bcrypt` and `werkzeug.security`.
* **Key Management**: Dynamic encryption key (`FERNET_KEY`) is automatically generated and managed in `.env`.

---

## 🗄️ Database Architecture

* **Database Engine**: **Neon Serverless PostgreSQL** (production/development) with local **SQLite** fallback.
* **Auto-Initialization**: Database tables (`admin`, `user_list`, `donor_list`, `trusted_hospitals`, `blood_requests`, `campaigns`, `reports`, `request_respond`) are automatically created on application startup if missing.
* **Migration Utility**: Script available in `BA/scripts/migrate_to_neon.py` to migrate existing SQLite databases to Neon PostgreSQL.

---

## 🚀 Quickstart & Installation

### 1. Clone & Set Up Virtual Environment

```bash
# Create Python virtual environment
python -m venv env

# Activate virtual environment (Windows)
env\Scripts\activate

# Activate virtual environment (macOS/Linux)
source env/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r BA/requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
# Encryption key (auto-generated if omitted)
FERNET_KEY=your_generated_fernet_key

# Neon PostgreSQL Database URL
DATABASE_URL=postgresql://<username>:<password>@<ep-hostname>.neon.tech/<dbname>?sslmode=require
```

> **Note**: If `DATABASE_URL` is omitted, the application will default to using local SQLite (`BA/zDB.sqlite3`).

### 4. Database Migration (Optional)

If migrating data from local SQLite to Neon PostgreSQL:

```bash
python BA/scripts/migrate_to_neon.py
```

### 5. Launch Application

```bash
python BA/app.py
```

Open your browser and navigate to `http://127.0.0.1:5000`.
