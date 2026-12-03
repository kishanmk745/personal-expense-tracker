
import pandas as pd

from algorithms import (
    UndoStack,
    ExpenseQueue,
    merge_sort,
    linear_search
)


# ==========================================
# TEST DATA
# ==========================================

expenses = pd.DataFrame([

    {
        "transaction_id": "T001",
        "description": "Lunch",
        "category": "Food",
        "amount": 300
    },

    {
        "transaction_id": "T002",
        "description": "Bus Ticket",
        "category": "Transportation",
        "amount": 100
    },

    {
        "transaction_id": "T003",
        "description": "Books",
        "category": "Education",
        "amount": 500
    },

    {
        "transaction_id": "T004",
        "description": "Dinner",
        "category": "Food",
        "amount": 200
    }

])


# ==========================================
# TEST STACK
# ==========================================

print("\n--- STACK TEST ---")

stack = UndoStack()

stack.push("ADD", expenses)

print("Stack size:", stack.size())

last_action = stack.pop()

print("Popped action:", last_action["action"])

print("Stack size after pop:", stack.size())


# ==========================================
# TEST QUEUE
# ==========================================

print("\n--- QUEUE TEST ---")

queue = ExpenseQueue()

queue.enqueue({"description": "Lunch", "amount": 100})
queue.enqueue({"description": "Books", "amount": 200})
queue.enqueue({"description": "Bus", "amount": 300})

print("Queue size:", queue.size())

print("First processed:", queue.dequeue())

print("Remaining queue:", queue.display())


# ==========================================
# TEST MERGE SORT
# ==========================================

print("\n--- MERGE SORT TEST ---")

sorted_expenses = merge_sort(expenses)

for expense in sorted_expenses:

    print(
        expense["description"],
        expense["amount"]
    )


# ==========================================
# TEST LINEAR SEARCH
# ==========================================

print("\n--- LINEAR SEARCH TEST ---")

results = linear_search(expenses, "Food")

for expense in results:

    print(
        expense["transaction_id"],
        expense["description"],
        expense["amount"]
    )


# ==========================================
# FINAL RESULT
# ==========================================

print("\nAll algorithm demonstrations completed!")
