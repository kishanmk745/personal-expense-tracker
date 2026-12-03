
from expense_manager import (
    add_expense,
    load_expenses,
    update_expense,
    delete_expense,
    get_expense,
    get_total_expenses,
    get_category_expenses
)

from datetime import date

print("=" * 45)
print(" PERSONAL EXPENSE TRACKER - CRUD TEST ")
print("=" * 45)

today = date.today().strftime("%Y-%m-%d")


# TEST 1: ADD EXPENSE

print("\nTEST 1: ADD EXPENSE")

expense = add_expense(
    today,
    "Hackathon Lunch",
    "Food",
    150,
    "UPI"
)

transaction_id = expense["transaction_id"]

print("Added:", expense)


# TEST 2: READ EXPENSES

print("\nTEST 2: READ EXPENSES")

df = load_expenses()

print(df.tail(3))

assert transaction_id in df["transaction_id"].values

print("Read successful!")


# TEST 3: UPDATE EXPENSE

print("\nTEST 3: UPDATE EXPENSE")

update_expense(
    transaction_id,
    today,
    "Updated Hackathon Lunch",
    "Food",
    200,
    "UPI"
)

updated = get_expense(transaction_id)

assert updated["description"] == "Updated Hackathon Lunch"
assert float(updated["amount"]) == 200

print("Update successful!")


# TEST 4: GET TOTAL

print("\nTEST 4: TOTAL EXPENSES")

print("Total expenditure:", get_total_expenses())


# TEST 5: CATEGORY ANALYSIS

print("\nTEST 5: CATEGORY ANALYSIS")

print(get_category_expenses())


# TEST 6: DELETE EXPENSE

print("\nTEST 6: DELETE EXPENSE")

delete_expense(transaction_id)

assert get_expense(transaction_id) is None

print("Delete successful!")


# TEST 7: VALIDATION

print("\nTEST 7: INVALID AMOUNT")

try:

    add_expense(
        today,
        "Invalid Expense",
        "Food",
        -100,
        "Cash"
    )

    raise AssertionError("Negative amount was accepted!")

except ValueError:

    print("Negative amount correctly rejected!")


print("\n" + "=" * 45)
print(" ALL CRUD TESTS PASSED SUCCESSFULLY!")
print("=" * 45)
