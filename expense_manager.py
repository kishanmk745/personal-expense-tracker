
import pandas as pd
from pathlib import Path
from datetime import datetime, date
from uuid import uuid4
import math
import os


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EXPENSE_FILE = DATA_DIR / "expenses.csv"

CATEGORIES = [
    "Food",
    "Transportation",
    "Education",
    "Shopping",
    "Entertainment",
    "Healthcare",
    "Rent",
    "Bills",
    "Other"
]

PAYMENT_METHODS = [
    "Cash",
    "UPI",
    "Debit Card",
    "Credit Card",
    "Net Banking"
]

COLUMNS = [
    "transaction_id",
    "date",
    "description",
    "category",
    "amount",
    "payment_method"
]



def initialize_csv():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not EXPENSE_FILE.exists():

        pd.DataFrame(columns=COLUMNS).to_csv(
            EXPENSE_FILE,
            index=False
        )


def load_expenses():

    initialize_csv()

    try:

        df = pd.read_csv(
            EXPENSE_FILE,
            dtype={"transaction_id": str},
            keep_default_na=False
        )

        # Add missing columns if necessary
        for column in COLUMNS:

            if column not in df.columns:
                df[column] = ""

        df = df[COLUMNS].copy()

        df["transaction_id"] = (
            df["transaction_id"].astype(str)
        )

        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        )

        return df

    except pd.errors.EmptyDataError:

        return pd.DataFrame(columns=COLUMNS)



def save_expenses(df):

    initialize_csv()

    df = df[COLUMNS].copy()

    df["transaction_id"] = (
        df["transaction_id"].astype(str)
    )

    # Write to a temporary file first
    temp_file = EXPENSE_FILE.with_suffix(".tmp")

    try:

        df.to_csv(
            temp_file,
            index=False
        )

        # Replace original file after successful write
        os.replace(
            temp_file,
            EXPENSE_FILE
        )

    finally:

        if temp_file.exists():
            temp_file.unlink()



def validate_expense(
    expense_date,
    description,
    category,
    amount,
    payment_method
):

    # Validate description
    if not isinstance(description, str):
        raise ValueError("Description must be text.")

    if not description.strip():
        raise ValueError("Description cannot be empty.")

    # Validate category
    if category not in CATEGORIES:
        raise ValueError("Invalid expense category.")

    # Validate payment metho
    if payment_method not in PAYMENT_METHODS:
        raise ValueError("Invalid payment method.")

    
    if isinstance(amount, bool):
        raise ValueError("Amount must be a valid number.")

    try:

        amount = float(amount)

    except (ValueError, TypeError, OverflowError):

        raise ValueError("Amount must be a valid number.")

    if not math.isfinite(amount) or amount <= 0:

        raise ValueError(
            "Expense amount must be greater than zero."
        )

    
    try:

        if isinstance(expense_date, datetime):
            parsed_date = expense_date.date()

        elif isinstance(expense_date, date):
            parsed_date = expense_date

        else:
            parsed_date = datetime.strptime(
                str(expense_date),
                "%Y-%m-%d"
            ).date()

    except (ValueError, TypeError, OverflowError):

        raise ValueError(
            "Invalid date. Use YYYY-MM-DD format."
        )

    # Prevent future dates
    if parsed_date > date.today():

        raise ValueError(
            "Future expense dates are not allowed."
        )

    return True


# ==========================================
# 6. ADD EXPENSE
# ==========================================

def add_expense(
    expense_date,
    description,
    category,
    amount,
    payment_method
):

    validate_expense(
        expense_date,
        description,
        category,
        amount,
        payment_method
    )

    df = load_expenses()

    existing_ids = set(
        df["transaction_id"].astype(str)
    )

    transaction_id = str(uuid4())[:8]

    while transaction_id in existing_ids:
        transaction_id = str(uuid4())[:8]

    # Normalize date
    if isinstance(expense_date, datetime):
        expense_date = expense_date.date()

    new_expense = {

        "transaction_id": transaction_id,
        "date": expense_date.isoformat()
        if isinstance(expense_date, date)
        else str(expense_date),

        "description": description.strip(),
        "category": category,
        "amount": float(amount),
        "payment_method": payment_method
    }

    df = pd.concat(
        [df, pd.DataFrame([new_expense])],
        ignore_index=True
    )

    save_expenses(df)

    return new_expense



def update_expense(
    transaction_id,
    expense_date,
    description,
    category,
    amount,
    payment_method
):

    validate_expense(
        expense_date,
        description,
        category,
        amount,
        payment_method
    )

    df = load_expenses()

    matches = (
        df["transaction_id"].astype(str)
        == str(transaction_id)
    )

    if matches.sum() == 0:
        raise ValueError("Transaction not found.")

    if matches.sum() > 1:
        raise ValueError("Duplicate transaction IDs detected.")

    if isinstance(expense_date, datetime):
        expense_date = expense_date.date()

    date_value = (
        expense_date.isoformat()
        if isinstance(expense_date, date)
        else str(expense_date)
    )

    df.loc[matches, [
        "date",
        "description",
        "category",
        "amount",
        "payment_method"
    ]] = [

        date_value,
        description.strip(),
        category,
        float(amount),
        payment_method
    ]

    save_expenses(df)

    return True




def delete_expense(transaction_id):

    df = load_expenses()

    matches = (
        df["transaction_id"].astype(str)
        == str(transaction_id)
    )

    if not matches.any():
        raise ValueError("Transaction not found.")

    if matches.sum() > 1:
        raise ValueError("Duplicate transaction IDs detected.")

    updated_df = df.loc[~matches].copy()

    save_expenses(updated_df)

    return True


def get_expense(transaction_id):

    df = load_expenses()

    matches = df[
        df["transaction_id"].astype(str)
        == str(transaction_id)
    ]

    if matches.empty:
        return None

    return matches.iloc[0].to_dict()



def get_total_expenses():

    df = load_expenses()

    if df.empty:
        return 0.0

    return float(df["amount"].sum())



def get_category_expenses():

    df = load_expenses()

    if df.empty:
        return pd.Series(dtype=float)

    return df.groupby("category")["amount"].sum()




initialize_csv()
