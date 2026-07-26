import os
import sys
from dotenv import load_dotenv

load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models import add_admin, get_admin_by_username

def main():
    username = sys.argv[1] if len(sys.argv) > 1 else "admin"
    email = sys.argv[2] if len(sys.argv) > 2 else "admin@bloodaid.com"
    password = sys.argv[3] if len(sys.argv) > 3 else "adminpassword123"

    existing = get_admin_by_username(username)
    if existing:
        print(f"[!] Admin user '{username}' already exists.")
        return

    add_admin(username, email, password)
    print("=" * 50)
    print(" [OK] Admin account created successfully!")
    print(f"      Username: {username}")
    print(f"      Email:    {email}")
    print(f"      Password: {password}")
    print("=" * 50)

if __name__ == '__main__':
    main()
