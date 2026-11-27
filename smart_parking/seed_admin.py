import os
import sys
import argparse
from datetime import datetime
import bcrypt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from mongodb_client import db, persist_mock_data

def hash_password(password: str) -> str:
    pwd_bytes = password.encode('utf-8')[:72]
    return bcrypt.hashpw(pwd_bytes, bcrypt.gensalt()).decode('utf-8')

def seed_admin(name="System Administrator", email="admin@parking.com", password="admin123", phone="+91 9876543210"):
    print("=" * 65)
    print("      SMART PARKING - SECURE INITIAL ADMIN SEED SCRIPT")
    print("=" * 65)
    
    clean_email = email.strip().lower()
    hashed_pwd = hash_password(password)
    
    existing = db.users.find_one({"$or": [{"email": clean_email}, {"role": "admin", "user_id": "admin-001"}]})
    
    if existing:
        admin_id = existing.get("user_id", "admin-001")
        print(f"Updating existing admin account ({admin_id}) with secure bcrypt hash...")
        db.users.update_one(
            {"_id": existing["_id"]},
            {"$set": {
                "name": name,
                "email": clean_email,
                "password_hash": hashed_pwd,
                "phone": phone,
                "role": "admin",
                "updated_at": datetime.utcnow().isoformat()
            }}
        )
    else:
        admin_id = "admin-001"
        new_admin = {
            "user_id": admin_id,
            "name": name,
            "email": clean_email,
            "password_hash": hashed_pwd,
            "phone": phone,
            "role": "admin",
            "created_at": datetime.utcnow().isoformat()
        }
        db.users.insert_one(new_admin)
        print(f"Created new primary admin account ({admin_id})...")
        
    persist_mock_data()
    print("-" * 65)
    print(" PRIMARY ADMIN ACCOUNT SEEDED SUCCESSFULLY!")
    print(f"  User ID:       {admin_id}")
    print(f"  Name:          {name}")
    print(f"  Email:         {clean_email}")
    print(f"  Password:      {password}")
    print(f"  Password Hash: {hashed_pwd}")
    print(f"  Role:          admin")
    print("-" * 65)
    print("Authentication note: Only existing authenticated admins can create")
    print("additional admin accounts via the system.")
    print("=" * 65)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed primary admin account for Smart Parking System.")
    parser.add_argument("--name", default="System Administrator", help="Admin Name")
    parser.add_argument("--email", default="admin@parking.com", help="Admin Email")
    parser.add_argument("--password", default="admin123", help="Admin Password")
    parser.add_argument("--phone", default="+91 9876543210", help="Admin Phone")
    args = parser.parse_args()
    seed_admin(name=args.name, email=args.email, password=args.password, phone=args.phone)
