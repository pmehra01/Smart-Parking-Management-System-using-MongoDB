import os
import json
import random
from datetime import datetime, timedelta
import pandas as pd
from mongodb_client import db, persist_mock_data

def seed_mongo():
    print("Seeding MongoDB collections...")
    
    # Check if locations already exist
    if db.parking_locations.count_documents({}) > 0:
        print("MongoDB already seeded, skipping.")
        return

    # 1. Users
    users_data = [
        {
            "user_id": "admin-001",
            "name": "Chief Admin",
            "email": "admin@parking.com",
            "password_hash": "admin123",
            "phone": "+91 9876543210",
            "role": "admin",
            "created_at": datetime.utcnow()
        },
        {
            "user_id": "user-001",
            "name": "Rahul Sharma",
            "email": "user@example.com",
            "password_hash": "user123",
            "phone": "+91 9123456789",
            "role": "user",
            "created_at": datetime.utcnow()
        }
    ]
    db.users.insert_many(users_data)
    print("Inserted users into MongoDB.")

    # 2. Locations & Slots
    locations_data = [
        {
            "location_id": "loc-1",
            "location_name": "City Center Mall Parking",
            "address": "MG Road, Commercial Plaza, Central District",
            "total_slots": 50,
            "hourly_rate": 40.0,
            "image_url": "https://images.unsplash.com/photo-1590674899484-d5640e854abe?w=800",
            "created_at": datetime.utcnow()
        },
        {
            "location_id": "loc-2",
            "location_name": "Apollo Hospital Parking",
            "address": "Bannerghatta Main Rd, Healthcare District",
            "total_slots": 30,
            "hourly_rate": 30.0,
            "image_url": "https://images.unsplash.com/photo-1506521781263-d8422e82f27a?w=800",
            "created_at": datetime.utcnow()
        },
        {
            "location_id": "loc-3",
            "location_name": "Cyber Tech Park Zone A",
            "address": "Electronic City Phase 1, IT Hub",
            "total_slots": 80,
            "hourly_rate": 50.0,
            "image_url": "https://images.unsplash.com/photo-1573348722427-f1d6819fdf98?w=800",
            "created_at": datetime.utcnow()
        },
        {
            "location_id": "loc-4",
            "location_name": "Metro Station P1",
            "address": "Indiranagar Metro Station Interchange",
            "total_slots": 40,
            "hourly_rate": 20.0,
            "image_url": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=800",
            "created_at": datetime.utcnow()
        }
    ]
    db.parking_locations.insert_many(locations_data)

    slots_to_insert = []
    for loc in locations_data:
        for s in range(1, loc["total_slots"] + 1):
            slot_type = "Regular"
            if s <= 4:
                slot_type = "EV Charging"
            elif s <= 8:
                slot_type = "Accessible"

            rand_val = random.random()
            if rand_val < 0.65:
                status = "Available"
            elif rand_val < 0.90:
                status = "Occupied"
            else:
                status = "Reserved"

            slots_to_insert.append({
                "slot_id": f"{loc['location_id']}-S{s:02d}",
                "location_id": loc["location_id"],
                "slot_number": f"P-{s:02d}",
                "slot_type": slot_type,
                "status": status
            })

    db.parking_slots.insert_many(slots_to_insert)
    print(f"Inserted {len(slots_to_insert)} slots into MongoDB.")

    # 3. Sample Demo Booking
    now = datetime.utcnow()
    sample_booking = {
        "booking_id": "BK-2026-DEMO01",
        "user_id": "user-001",
        "slot_id": "loc-1-S05",
        "vehicle_number": "KA-01-MJ-5566",
        "start_time": now + timedelta(hours=1),
        "end_time": now + timedelta(hours=3),
        "booking_status": "Confirmed",
        "created_at": now
    }
    db.bookings.insert_one(sample_booking)

    sample_payment = {
        "payment_id": "PAY-DEMO01",
        "booking_id": "BK-2026-DEMO01",
        "amount": 80.0,
        "payment_method": "UPI",
        "payment_status": "Successful",
        "payment_date": now
    }
    db.payments.insert_one(sample_payment)

    ticket_data = json.dumps({
        "booking_id": "BK-2026-DEMO01",
        "location": "City Center Mall Parking",
        "slot": "P-05",
        "vehicle": "KA-01-MJ-5566",
        "valid_until": (now + timedelta(hours=3)).isoformat()
    })
    db.qr_tickets.insert_one({
        "ticket_id": "TKT-DEMO01",
        "booking_id": "BK-2026-DEMO01",
        "qr_code_data": ticket_data,
        "ticket_status": "Active",
        "issued_at": now
    })

    # Save to disk
    persist_mock_data()
    print("MongoDB seeding complete!")

if __name__ == "__main__":
    seed_mongo()
