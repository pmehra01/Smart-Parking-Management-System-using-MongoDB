import os
import json
import pymongo
from pymongo import MongoClient

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = "smart_parking_db"

def get_database():
    try:
        # Try real MongoDB with a 2-second timeout
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=2000)
        client.admin.command('ping')
        print(f"Connected successfully to live MongoDB at {MONGODB_URI}!")
        db = client[DB_NAME]
        return db, "live_mongodb"
    except Exception as e:
        print(f"Local/Remote MongoDB server not reachable ({e}). Using persistent MongoDB mock storage.")
        import mongomock
        mock_client = mongomock.MongoClient()
        mock_db = mock_client[DB_NAME]
        
        # Load any existing persisted data
        store_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mongodb_data.json")
        if os.path.exists(store_path):
            try:
                with open(store_path, "r", encoding="utf-8") as f:
                    saved_data = json.load(f)
                    for col_name, docs in saved_data.items():
                        if docs:
                            mock_db[col_name].insert_many(docs)
                print("Loaded persisted MongoDB mock data from mongodb_data.json.")
            except Exception as read_err:
                print(f"Warning reading mock store: {read_err}")
                
        return mock_db, "mock_mongodb"

db, db_type = get_database()

def persist_mock_data():
    """Saves mock data to mongodb_data.json on disk so records persist across restarts."""
    if db_type == "mock_mongodb":
        store_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mongodb_data.json")
        data_to_save = {}
        for col_name in ["users", "parking_locations", "parking_slots", "bookings", "payments", "parking_sessions", "qr_tickets", "parking_history", "admin_invitations", "otp_verifications"]:
            docs = list(db[col_name].find({}, {"_id": 0}))
            data_to_save[col_name] = docs
        with open(store_path, "w", encoding="utf-8") as f:
            json.dump(data_to_save, f, indent=2, default=str)
