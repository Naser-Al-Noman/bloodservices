import sqlite3
import os
from werkzeug.security import *
from encryption import *
from datetime import *
from dotenv import load_dotenv

load_dotenv()

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    HAS_PSYCOPG2 = True
except ImportError:
    HAS_PSYCOPG2 = False



def get_db_connection():
    url = os.getenv('DATABASE_URL')
    if url:
        if not HAS_PSYCOPG2:
            raise ImportError("psycopg2 is required when DATABASE_URL is provided.")
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        conn = psycopg2.connect(url)
        return conn, 'postgres'
    else:
        db_path = os.getenv('DB_PATH', os.path.join(os.path.dirname(__file__), 'zDB.sqlite3'))
        conn = sqlite3.connect(db_path)
        return conn, 'sqlite'


def _execute(query, params=(), fetchone=False, fetchall=False, commit=False, dict_cursor=False):
    conn, engine = get_db_connection()
    try:
        if engine == 'postgres':
            query_mod = query.replace('?', '%s')
            if dict_cursor:
                cursor = conn.cursor(cursor_factory=RealDictCursor)
            else:
                cursor = conn.cursor()
            cursor.execute(query_mod, params)
        else:
            if dict_cursor:
                conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)

        result = None
        if fetchone:
            result = cursor.fetchone()
        elif fetchall:
            result = cursor.fetchall()

        if commit:
            conn.commit()
        return result
    finally:
        conn.close()


def init_db():
    conn, engine = get_db_connection()
    cursor = conn.cursor()
    try:
        if engine == 'postgres':
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS admin (
                    admin_name TEXT,
                    admin_email TEXT,
                    pass TEXT
                );
                CREATE TABLE IF NOT EXISTS user_list (
                    username TEXT PRIMARY KEY,
                    name TEXT,
                    contact TEXT,
                    email TEXT,
                    pass TEXT,
                    age TEXT,
                    blood_group TEXT,
                    NID TEXT,
                    gender TEXT,
                    police_station TEXT,
                    city TEXT
                );
                CREATE TABLE IF NOT EXISTS donor_list (
                    username TEXT PRIMARY KEY,
                    previous_donation TEXT,
                    approver_hospital TEXT
                );
                CREATE TABLE IF NOT EXISTS trusted_hospitals (
                    hospital_name TEXT PRIMARY KEY,
                    hospital_mail TEXT,
                    hotline TEXT,
                    location TEXT
                );
                CREATE TABLE IF NOT EXISTS blood_requests (
                    request_id SERIAL PRIMARY KEY,
                    request_by TEXT NOT NULL,
                    name TEXT NOT NULL,
                    age TEXT,
                    blood_group TEXT,
                    quantity TEXT,
                    hospital_unit TEXT,
                    hospital_name TEXT,
                    date_needed TEXT,
                    contact TEXT,
                    reason TEXT,
                    responders TEXT
                );
                CREATE TABLE IF NOT EXISTS campaigns (
                    campaign_id SERIAL PRIMARY KEY,
                    venue TEXT NOT NULL,
                    start_date TEXT,
                    end_date TEXT
                );
                CREATE TABLE IF NOT EXISTS reports (
                    report_no SERIAL PRIMARY KEY,
                    reported_by TEXT,
                    donor_contact TEXT,
                    report_box TEXT
                );
                CREATE TABLE IF NOT EXISTS request_respond (
                    response_id SERIAL PRIMARY KEY,
                    b_request_id INTEGER NOT NULL REFERENCES blood_requests(request_id),
                    d_respond_id TEXT NOT NULL,
                    bags INTEGER NOT NULL,
                    donation_dt TEXT NOT NULL
                );
            """)
            conn.commit()
        else:
            cursor.executescript("""
                CREATE TABLE IF NOT EXISTS admin (admin_name TEXT, admin_email TEXT, pass TEXT);
                CREATE TABLE IF NOT EXISTS user_list (username TEXT PRIMARY KEY, name TEXT, contact TEXT, email TEXT, pass TEXT, age TEXT, blood_group TEXT, NID TEXT, gender TEXT, police_station TEXT, city TEXT);
                CREATE TABLE IF NOT EXISTS donor_list (username TEXT PRIMARY KEY, previous_donation TEXT, approver_hospital TEXT);
                CREATE TABLE IF NOT EXISTS trusted_hospitals (hospital_name TEXT PRIMARY KEY, hospital_mail TEXT, hotline TEXT, location TEXT);
                CREATE TABLE IF NOT EXISTS blood_requests (request_id INTEGER PRIMARY KEY AUTOINCREMENT, request_by TEXT NOT NULL, name TEXT NOT NULL, age INTEGER, blood_group TEXT, quantity INTEGER, hospital_unit TEXT, hospital_name TEXT, date_needed TEXT, contact TEXT, reason TEXT, responders TEXT);
                CREATE TABLE IF NOT EXISTS campaigns (campaign_id INTEGER PRIMARY KEY AUTOINCREMENT, venue TEXT NOT NULL, start_date TEXT, end_date TEXT);
                CREATE TABLE IF NOT EXISTS reports (report_no INTEGER PRIMARY KEY AUTOINCREMENT, reported_by TEXT, donor_contact TEXT, report_box TEXT);
                CREATE TABLE IF NOT EXISTS request_respond (response_id INTEGER PRIMARY KEY AUTOINCREMENT, b_request_id INTEGER NOT NULL, d_respond_id TEXT NOT NULL, bags INTEGER NOT NULL, donation_dt TEXT NOT NULL, FOREIGN KEY(b_request_id) REFERENCES blood_requests(request_id));
            """)
            conn.commit()
    finally:
        conn.close()


# Auto initialize tables
try:
    init_db()
except Exception as e:
    print(f"Database setup note: {e}")


def insert_user(data):
    query = "INSERT INTO user_list (username, name, contact, email, pass, age, blood_group, NID, gender, police_station, city) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
    params = (
        data['username'],
        encrypt_data(data['name']),
        encrypt_data(data['contact']),
        encrypt_data(data['email']),
        data['password'],  
        encrypt_data(data['age']),
        encrypt_data(data['blood_group']),
        encrypt_data(data['nid']),
        encrypt_data(data['gender']),
        encrypt_data(data['police_station']),
        encrypt_data(data['city'])
    )
    _execute(query, params, commit=True)


def get_user_list():
    query = "SELECT username, name, age, blood_group, contact, police_station, city FROM user_list"
    users = _execute(query, fetchall=True) or []

    decrypted_users = []
    for user in users:
        try:
            decrypted_user = {
                'username': user[0],
                'name': decrypt_data(user[1]),
                'age': decrypt_data(user[2]),
                'blood_group': decrypt_data(user[3]),
                'contact': decrypt_data(user[4]),
                'police_station': decrypt_data(user[5]),
                'city': decrypt_data(user[6]),
            }
            decrypted_users.append(decrypted_user)
        except Exception as e:
            print(f"Skipping user due to decryption error: {e}")
            continue

    return decrypted_users


def check_duplicate_fields(username, email, nid, contact):
    conn, engine = get_db_connection()
    cursor = conn.cursor()
    q = lambda sql: sql.replace('?', '%s') if engine == 'postgres' else sql

    errors = {}
    try:
        cursor.execute(q("SELECT 1 FROM user_list WHERE username = ?"), (username,))
        if cursor.fetchone():
            errors['u'] = "  *User Name Exists! Create another one."
        cursor.execute(q("SELECT 1 FROM user_list WHERE email = ?"), (email,))
        if cursor.fetchone():
            errors['e'] = "  *Email Exists! Use another one."
        cursor.execute(q("SELECT 1 FROM user_list WHERE NID = ?"), (nid,))
        if cursor.fetchone():
            errors['n'] = "  *NID Exists!"
        cursor.execute(q("SELECT 1 FROM user_list WHERE contact = ?"), (contact,))
        if cursor.fetchone():
            errors['c'] = "  *Contact Exists! Use another one."
    finally:
        conn.close()

    return errors


def get_user_by_username(username):
    user = _execute("SELECT username, name, contact, email, pass, age, blood_group, NID, gender, police_station, city FROM user_list WHERE username = ?", (username,), fetchone=True)
    if not user:
        return None

    return {
        'username': user[0],
        'name': decrypt_data(user[1]),
        'contact': decrypt_data(user[2]),
        'email': decrypt_data(user[3]),
        'password': user[4],
        'age': decrypt_data(user[5]),
        'blood_group': decrypt_data(user[6]),
        'nid': decrypt_data(user[7]),
        'gender': decrypt_data(user[8]),
        'police_station': decrypt_data(user[9]),
        'city': decrypt_data(user[10]),
    }


def get_admin_by_username(username):
    admins = _execute("SELECT admin_name, admin_email, pass FROM admin", fetchall=True) or []

    for admin in admins:
        admin_name, admin_email, password = admin
        decrypted_admin_name = decrypt_data(admin_name)

        if decrypted_admin_name == username:
            admin_email = decrypt_data(admin_email)
            return {
                'admin_name': decrypted_admin_name,
                'admin_email': admin_email,
                'pass': password
            }
    return None


def add_admin(username, email, password):
    admin_name_enc = encrypt_data(username)
    admin_email_enc = encrypt_data(email)
    pass_hash = generate_password_hash(password)
    _execute(
        "INSERT INTO admin (admin_name, admin_email, pass) VALUES (?, ?, ?)",
        (admin_name_enc, admin_email_enc, pass_hash),
        commit=True
    )



def get_user_count():
    res = _execute("SELECT COUNT(*) FROM user_list", fetchone=True)
    return res[0] if res else 0


def get_donor_count():
    res = _execute("SELECT COUNT(*) FROM donor_list", fetchone=True)
    return res[0] if res else 0


def get_hospital_count():
    res = _execute("SELECT COUNT(*) FROM trusted_hospitals", fetchone=True)
    return res[0] if res else 0


def user_exists_by_contact(contact):
    all_contacts = _execute("SELECT contact FROM user_list", fetchall=True) or []
    for (stored_contact,) in all_contacts:
        try:
            decrypted = decrypt_data(stored_contact)
        except Exception:
            decrypted = stored_contact

        if decrypted == contact:
            return True
    return False


def get_username_by_contact(donor_contact):
    users = _execute("SELECT username, contact FROM user_list", fetchall=True) or []
    for user in users:
        username = user[0] if isinstance(user, tuple) else user['username']
        contact_val = user[1] if isinstance(user, tuple) else user['contact']
        decrypted_contact = decrypt_data(contact_val)
        if decrypted_contact == donor_contact:
            return username
    return None


def submit_report(reported_by, contact, reason):
    encrypted_contact = encrypt_data(contact)
    encrypted_reason = encrypt_data(reason)
    _execute(
        "INSERT INTO reports (reported_by, donor_contact, report_box) VALUES (?, ?, ?)",
        (reported_by, encrypted_contact, encrypted_reason),
        commit=True
    )


def get_all_reports():
    reports = _execute("SELECT reported_by, donor_contact, report_box FROM reports", fetchall=True, dict_cursor=True) or []

    decrypted_reports = []
    for report in reports:
        reported_by = report['reported_by']
        donor_contact = decrypt_data(report['donor_contact'])
        report_box = decrypt_data(report['report_box'])
        
        report_username = get_username_by_contact(donor_contact)
        
        decrypted_reports.append({
            'reported_by': reported_by,
            'username': report_username,
            'report_box': report_box
        })

    return decrypted_reports


def get_user_password(username):
    res = _execute("SELECT pass FROM user_list WHERE username = ?", (username,), fetchone=True)
    return res[0] if res else None


def update_user_password(username, new_password_hash):
    _execute("UPDATE user_list SET pass = ? WHERE username = ?", (new_password_hash, username), commit=True)


def delete_user(username):
    _execute("DELETE FROM user_list WHERE username = ?", (username,), commit=True)


def is_trusted_hospital(hospital_name):
    res = _execute("SELECT hospital_name FROM trusted_hospitals WHERE hospital_name = ?", (hospital_name,), fetchone=True)
    return res is not None


def is_already_donor(username):
    res = _execute("SELECT username FROM donor_list WHERE username = ?", (username,), fetchone=True)
    return res is not None


def add_donor(username, donation_date, approver_hospital):
    encrypted_donation_date = encrypt_data(donation_date)
    encrypted_approver_hospital = encrypt_data(approver_hospital)
    _execute(
        "INSERT INTO donor_list (username, previous_donation, approver_hospital) VALUES (?, ?, ?)",
        (username, encrypted_donation_date, encrypted_approver_hospital),
        commit=True
    )


def remove_donor(username):
    _execute("DELETE FROM donor_list WHERE username = ?", (username,), commit=True)


def get_donor_list():
    query = """
        SELECT u.username, u.name, u.age, u.blood_group, u.contact, u.police_station, u.city
        FROM donor_list d
        INNER JOIN user_list u ON d.username = u.username
    """
    donors = _execute(query, fetchall=True) or []

    decrypted_donors = []
    for donor in donors:
        try:
            decrypted_donor = {
                'username': donor[0],
                'name': decrypt_data(donor[1]),
                'age': decrypt_data(donor[2]),
                'blood_group': decrypt_data(donor[3]),
                'contact': decrypt_data(donor[4]),
                'police_station': decrypt_data(donor[5]),
                'city': decrypt_data(donor[6]),
            }
            decrypted_donors.append(decrypted_donor)
        except Exception as e:
            print(f"Skipping donor due to decryption error: {e}")
            continue
    
    return decrypted_donors


def delete_donor(username):
    _execute("DELETE FROM donor_list WHERE username = ?", (username,), commit=True)


def insert_blood_request(request_by, name, age, blood_group, quantity, hospital_unit, hospital_name, date_needed, contact, reason):
    name_enc = encrypt_data(name)
    age_enc = encrypt_data(str(age))
    blood_group_enc = encrypt_data(blood_group)
    quantity_enc = encrypt_data(str(quantity))
    hospital_unit_enc = encrypt_data(hospital_unit)
    hospital_name_enc = encrypt_data(hospital_name)
    date_needed_enc = encrypt_data(date_needed)
    contact_enc = encrypt_data(contact)
    reason_enc = encrypt_data(reason)

    query = '''INSERT INTO blood_requests 
              (request_by, name, age, blood_group, quantity, hospital_unit, hospital_name, date_needed, contact, reason) 
              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
    _execute(query, (request_by, name_enc, age_enc, blood_group_enc, quantity_enc,
                     hospital_unit_enc, hospital_name_enc, date_needed_enc,
                     contact_enc, reason_enc), commit=True)


def get_all_blood_requests():
    query = 'SELECT request_id, request_by, name, age, blood_group, quantity, hospital_unit, hospital_name, date_needed, contact, reason, responders FROM blood_requests'
    rows = _execute(query, fetchall=True) or []

    decrypted_requests = []
    for blood in rows:
        decrypted = {
            'id': blood[0],
            'request_by': blood[1],
            'name': decrypt_data(blood[2]),
            'age': decrypt_data(blood[3]),
            'blood_group': decrypt_data(blood[4]),
            'quantity': decrypt_data(blood[5]),
            'hospital_unit': decrypt_data(blood[6]),
            'hospital_name': decrypt_data(blood[7]),
            'date_needed': decrypt_data(blood[8]),
            'contact': decrypt_data(blood[9]),
            'reason': decrypt_data(blood[10]),
            'location': "Contact for Location"
        }
        if len(blood) > 11:
            decrypted['responders'] = blood[11]
        decrypted_requests.append(decrypted)
    
    return decrypted_requests


def get_active_blood_requests():
    requests = get_all_blood_requests()
    today = datetime.now().date()
    active = []
    for r in requests:
        try:
            qty = int(r.get('quantity', 0))
        except Exception:
            qty = 0
        try:
            dt = datetime.strptime(r.get('date_needed', ''), '%Y-%m-%d').date()
        except Exception:
            dt = None
        if qty > 0 and dt is not None and dt >= today:
            active.append(r)
    return active


def get_campaigns():
    current_date = datetime.now().strftime("%Y-%m-%d")
    query = '''
        SELECT c.venue, c.start_date, c.end_date, h.location
        FROM campaigns c
        JOIN trusted_hospitals h ON c.venue = h.hospital_name
        WHERE c.end_date >= ?
    '''
    campaigns = _execute(query, (current_date,), fetchall=True) or []
    
    return [{
        'venue': row[0],
        'start_date': row[1],
        'end_date': row[2],
        'location': row[3]
    } for row in campaigns]


def is_user_donor(username):
    res = _execute("SELECT 1 FROM donor_list WHERE username = ?", (username,), fetchone=True)
    return res is not None


def add_trusted_hospital(name, email, hotline, location):
    _execute("""
        INSERT INTO trusted_hospitals (hospital_name, hospital_mail, hotline, location)
        VALUES (?, ?, ?, ?)
    """, (name, email, hotline, location), commit=True)


def get_trusted_hospitals():
    hospitals = _execute("""
        SELECT hospital_name, hospital_mail, hotline, location
        FROM trusted_hospitals
        ORDER BY hospital_name ASC
    """, fetchall=True) or []
    
    return [{'name': row[0], 'email': row[1], 'hotline': row[2], 'location': row[3]} for row in hospitals]


def delete_trusted_hospital_by_email(hospital_mail):
    _execute("DELETE FROM trusted_hospitals WHERE hospital_mail = ?", (hospital_mail,), commit=True)


def add_campaign(venue, start_date, end_date):
    _execute("INSERT INTO campaigns (venue, start_date, end_date) VALUES (?, ?, ?)", (venue, start_date, end_date), commit=True)


def delete_campaign(venue, start_date):
    _execute("DELETE FROM campaigns WHERE venue = ? AND start_date = ?", (venue, start_date), commit=True)


def get_blood_request_by_id(request_id):
    row = _execute(
        'SELECT request_id, request_by, name, age, blood_group, quantity, hospital_unit, hospital_name, date_needed, contact, reason FROM blood_requests WHERE request_id = ?',
        (request_id,), fetchone=True
    )
    if not row:
        return None
    return {
        'id': row[0],
        'request_by': row[1],
        'name': decrypt_data(row[2]),
        'age': decrypt_data(row[3]),
        'blood_group': decrypt_data(row[4]),
        'quantity': decrypt_data(row[5]),
        'hospital_unit': decrypt_data(row[6]),
        'hospital_name': decrypt_data(row[7]),
        'date_needed': decrypt_data(row[8]),
        'contact': decrypt_data(row[9]),
        'reason': decrypt_data(row[10]),
    }


def respond_to_blood_request(request_id, donor_username, bags):
    try:
        bags = int(bags)
    except Exception:
        return False, 'Invalid bags value.'
    if bags < 1 or bags > 2:
        return False, 'You can donate at most 2 bags.'

    conn, engine = get_db_connection()
    cursor = conn.cursor()
    q = lambda sql: sql.replace('?', '%s') if engine == 'postgres' else sql

    try:
        cursor.execute(q('SELECT quantity FROM blood_requests WHERE request_id = ?'), (request_id,))
        row = cursor.fetchone()
        if not row:
            conn.rollback()
            return False, 'Request not found.'

        try:
            current_qty = int(decrypt_data(row[0]))
        except Exception:
            conn.rollback()
            return False, 'Failed to read current quantity.'

        if current_qty <= 0:
            conn.rollback()
            return False, 'This request is already fulfilled.'
        if bags > current_qty:
            conn.rollback()
            return False, 'Cannot donate more than remaining need.'

        new_qty_enc = encrypt_data(str(current_qty - bags))
        
        cursor.execute(q('SELECT responders FROM blood_requests WHERE request_id = ?'), (request_id,))
        existing = cursor.fetchone()
        existing_list = []
        if existing and existing[0]:
            existing_list = [x.strip() for x in str(existing[0]).split(',') if x.strip()]
        if donor_username not in existing_list:
            existing_list.append(donor_username)
        responders_val = ','.join(existing_list)

        cursor.execute(q('UPDATE blood_requests SET quantity = ?, responders = ? WHERE request_id = ?'), (new_qty_enc, responders_val, request_id))

        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute(
            q('INSERT INTO request_respond (b_request_id, d_respond_id, bags, donation_dt) VALUES (?, ?, ?, ?)'),
            (request_id, donor_username, bags, now)
        )
        conn.commit()
        return True, 'Response recorded.'
    except Exception as e:
        try:
            conn.rollback()
        except Exception:
            pass
        return False, 'Error processing response.'
    finally:
        conn.close()


def get_responders_grouped():
    rows = _execute('SELECT b_request_id, d_respond_id FROM request_respond ORDER BY response_id ASC', fetchall=True) or []
    grouped = {}
    for req_id, donor in rows:
        grouped.setdefault(req_id, [])
        if donor not in grouped[req_id]:
            grouped[req_id].append(donor)
    return grouped


def delete_blood_request(request_id, username):
    conn, engine = get_db_connection()
    cursor = conn.cursor()
    q = lambda sql: sql.replace('?', '%s') if engine == 'postgres' else sql
    try:
        cursor.execute(q('SELECT request_id FROM blood_requests WHERE request_id = ? AND request_by = ?'), (request_id, username))
        row = cursor.fetchone()
        if not row:
            conn.rollback()
            return False
        cursor.execute(q('DELETE FROM request_respond WHERE b_request_id = ?'), (request_id,))
        cursor.execute(q('DELETE FROM blood_requests WHERE request_id = ?'), (request_id,))
        conn.commit()
        return True
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        return False
    finally:
        conn.close()
