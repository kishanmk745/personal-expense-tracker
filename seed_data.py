from datetime import date, timedelta
from uuid import uuid4
import pandas as pd

from expense_manager import (
    load_expenses,
    save_expenses,
    validate_expense,
    CATEGORIES,
    PAYMENT_METHODS,
    COLUMNS,
    EXPENSE_FILE,
)


def build_sample_transactions():
    """Return 55 realistic student expenses across 3 months and all categories."""
    today = date.today()

    # Format: (days_ago, description, category, amount, payment_method)
    raw_samples = [
        # --- Current Month (Days 0 to 27) ---
        (0, "Breakfast idli and filter coffee", "Food", 65.00, "UPI"),
        (1, "BMTC daily bus pass", "Transportation", 70.00, "Cash"),
        (1, "Python data structures spiral notebook", "Education", 140.00, "UPI"),
        (2, "Canteen thali lunch", "Food", 95.00, "UPI"),
        (3, "Mobile prepaid recharge 28 days", "Bills", 299.00, "UPI"),
        (4, "PG monthly room rent", "Rent", 6500.00, "Net Banking"),
        (5, "Auto rickshaw to tech fest venue", "Transportation", 120.00, "UPI"),
        (6, "Printout and spiral binding for lab record", "Education", 185.00, "Cash"),
        (7, "Weekend masala dosa and juice", "Food", 130.00, "UPI"),
        (8, "Pharmacy paracetamol and vitamin C", "Healthcare", 160.00, "UPI"),
        (9, "Movie ticket evening show", "Entertainment", 280.00, "Credit Card"),
        (10, "USB-C braided charging cable", "Shopping", 349.00, "Debit Card"),
        (11, "Metro smart card top-up", "Transportation", 250.00, "UPI"),
        (12, "Evening tea and samosa with teammates", "Food", 80.00, "Cash"),
        (13, "Cloud lab practice credits", "Education", 450.00, "Debit Card"),
        (14, "Electricity share for PG room", "Bills", 420.00, "UPI"),
        (15, "Laundry and ironing service", "Other", 180.00, "Cash"),
        (16, "Dinner biryani parcel", "Food", 210.00, "UPI"),
        (17, "Haircut and grooming", "Other", 150.00, "Cash"),
        (18, "Cotton hoodie casual wear", "Shopping", 899.00, "Credit Card"),

        # --- Previous Month (Days 30 to 58) ---
        (30, "PG monthly room rent", "Rent", 6500.00, "Net Banking"),
        (31, "Broadband Wi-Fi monthly split", "Bills", 350.00, "UPI"),
        (32, "Reference book for Operating Systems", "Education", 540.00, "Debit Card"),
        (33, "South Indian meals lunch", "Food", 110.00, "UPI"),
        (34, "Bus ticket to city library", "Transportation", 55.00, "Cash"),
        (35, "Badminton court hourly booking", "Entertainment", 240.00, "UPI"),
        (36, "Dental checkup consultation", "Healthcare", 400.00, "Debit Card"),
        (37, "Stationery pens, highlighters, sticky notes", "Education", 125.00, "Cash"),
        (38, "Pizza night with hostel friends", "Food", 460.00, "Credit Card"),
        (39, "Cab share to railway station", "Transportation", 190.00, "UPI"),
        (41, "Running shoes for morning workout", "Shopping", 1499.00, "Credit Card"),
        (42, "Mobile prepaid recharge", "Bills", 299.00, "UPI"),
        (44, "Fruit bowl and cold coffee", "Food", 115.00, "UPI"),
        (46, "Hackathon registration fee", "Education", 300.00, "UPI"),
        (48, "OTT student plan subscription", "Entertainment", 149.00, "Debit Card"),
        (50, "Courier parcel charges", "Other", 95.00, "Cash"),
        (52, "First-aid bandages and antiseptic", "Healthcare", 135.00, "Cash"),
        (54, "Metro card recharge", "Transportation", 300.00, "UPI"),
        (56, "Grocery snacks and oats", "Food", 320.00, "Debit Card"),

        # --- Two Months Ago (Days 60 to 85) ---
        (60, "PG monthly room rent", "Rent", 6500.00, "Net Banking"),
        (61, "Electricity and water bill share", "Bills", 460.00, "UPI"),
        (62, "Algorithm design workbook", "Education", 390.00, "Debit Card"),
        (63, "Cafeteria lunch combo", "Food", 105.00, "UPI"),
        (64, "Auto fare to college campus", "Transportation", 85.00, "Cash"),
        (66, "Wireless optical mouse", "Shopping", 599.00, "Credit Card"),
        (68, "Eye drop and pharmacist consultation", "Healthcare", 210.00, "UPI"),
        (70, "Weekend cricket turf split", "Entertainment", 320.00, "UPI"),
        (72, "Paneer roll and lime soda", "Food", 120.00, "Cash"),
        (74, "College ID card lanyard and holder", "Other", 60.00, "Cash"),
        (76, "Bus pass monthly renewal", "Transportation", 650.00, "Debit Card"),
        (78, "Internet broadband bill share", "Bills", 350.00, "UPI"),
        (80, "Photocopy of previous year question papers", "Education", 110.00, "Cash"),
        (82, "Dinner dosa and filter coffee", "Food", 135.00, "UPI"),
        (84, "Backpack rain cover", "Shopping", 275.00, "UPI"),
        (85, "Museum and planetarium entry ticket", "Entertainment", 180.00, "Cash"),
    ]

    records = []
    for days_ago, desc, cat, amt, pay in raw_samples:
        tx_date = today - timedelta(days=days_ago)
        validate_expense(tx_date, desc, cat, amt, pay)
        records.append({
            "date": tx_date.isoformat(),
            "description": desc.strip(),
            "category": cat,
            "amount": round(float(amt), 2),
            "payment_method": pay,
        })
    return records


def seed_expenses():
    """Insert sample transactions into data/expenses.csv without duplicating existing rows."""
    df = load_expenses()

    existing_ids = set(df["transaction_id"].astype(str).str.strip())
    existing_signatures = set()

    for _, row in df.iterrows():
        sig = (
            str(row.get("date", "")).strip(),
            str(row.get("description", "")).strip().lower(),
            str(row.get("category", "")).strip(),
            round(float(row.get("amount", 0.0) or 0.0), 2),
        )
        existing_signatures.add(sig)

    samples = build_sample_transactions()
    new_rows = []

    for item in samples:
        sig = (
            item["date"],
            item["description"].lower(),
            item["category"],
            item["amount"],
        )
        if sig in existing_signatures:
            continue

        tx_id = str(uuid4())[:8]
        while tx_id in existing_ids:
            tx_id = str(uuid4())[:8]

        existing_ids.add(tx_id)
        existing_signatures.add(sig)

        new_rows.append({
            "transaction_id": tx_id,
            "date": item["date"],
            "description": item["description"],
            "category": item["category"],
            "amount": item["amount"],
            "payment_method": item["payment_method"],
        })

    if new_rows:
        updated_df = pd.concat(
            [df, pd.DataFrame(new_rows, columns=COLUMNS)],
            ignore_index=True,
        )
        save_expenses(updated_df)
        print(f"Added {len(new_rows)} new sample transactions to {EXPENSE_FILE}.")
        print(f"Total transactions in database: {len(updated_df)}")
    else:
        print(f"No new records added — all sample transactions already exist in {EXPENSE_FILE}.")
        print(f"Total transactions in database: {len(df)}")


if __name__ == "__main__":
    seed_expenses()