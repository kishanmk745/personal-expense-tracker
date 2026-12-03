
from collections import deque
import pandas as pd


# ==========================================
# 1. STACK - UNDO FUNCTIONALITY
# ==========================================

class UndoStack:

    def __init__(self):
        self.stack = []

    # Push operation
    def push(self, action, previous_data):

        self.stack.append({
            "action": action,
            "data": previous_data.copy(deep=True)
        })

    # Pop operation
    def pop(self):

        if self.is_empty():
            return None

        return self.stack.pop()

    # Peek operation
    def peek(self):

        if self.is_empty():
            return None

        return self.stack[-1]

    # Check whether stack is empty
    def is_empty(self):

        return len(self.stack) == 0

    # Stack size
    def size(self):

        return len(self.stack)

    # Clear stack
    def clear(self):

        self.stack.clear()


# ==========================================
# 2. QUEUE - PENDING EXPENSES
# ==========================================

class ExpenseQueue:

    def __init__(self):
        self.queue = deque()

    # Add pending expense
    def enqueue(self, expense):

        self.queue.append(expense.copy())

    # Process first pending expense
    def dequeue(self):

        if self.is_empty():
            return None

        return self.queue.popleft()

    # View first pending expense
    def front(self):

        if self.is_empty():
            return None

        return self.queue[0]

    # Check queue
    def is_empty(self):

        return len(self.queue) == 0

    # Queue size
    def size(self):

        return len(self.queue)

    # Display pending expenses
    def display(self):

        return list(self.queue)


# ==========================================
# 3. MERGE SORT - SORT EXPENSES
# ==========================================

def merge_sort(expenses, descending=False):

    # Convert DataFrame into list of records
    if isinstance(expenses, pd.DataFrame):

        records = expenses.to_dict("records")

    else:

        records = list(expenses)

    # Base condition
    if len(records) <= 1:
        return records

    # Divide the list
    middle = len(records) // 2

    left = merge_sort(
        records[:middle],
        descending
    )

    right = merge_sort(
        records[middle:],
        descending
    )

    # Merge sorted halves
    return merge(left, right, descending)


def merge(left, right, descending=False):

    result = []

    i = 0
    j = 0

    while i < len(left) and j < len(right):

        left_amount = float(left[i]["amount"])
        right_amount = float(right[j]["amount"])

        if descending:

            condition = left_amount >= right_amount

        else:

            condition = left_amount <= right_amount

        if condition:

            result.append(left[i])
            i += 1

        else:

            result.append(right[j])
            j += 1

    # Add remaining records
    result.extend(left[i:])
    result.extend(right[j:])

    return result


# ==========================================
# 4. LINEAR SEARCH - FIND EXPENSES
# ==========================================

def linear_search(expenses, search_value):

    # Convert DataFrame into records
    if isinstance(expenses, pd.DataFrame):

        records = expenses.to_dict("records")

    else:

        records = list(expenses)

    search_value = str(search_value).strip().lower()

    results = []

    # Check each transaction one by one
    for expense in records:

        transaction_id = str(
            expense.get("transaction_id", "")
        ).lower()

        description = str(
            expense.get("description", "")
        ).lower()

        category = str(
            expense.get("category", "")
        ).lower()

        # Search by ID, description or category
        if (
            search_value in transaction_id
            or search_value in description
            or search_value in category
        ):

            results.append(expense)

    return results


# ==========================================
# 5. ALGORITHM INFORMATION
# ==========================================

def get_algorithm_info():

    return {

        "Stack": "LIFO - Last In First Out",

        "Queue": "FIFO - First In First Out",

        "Merge Sort": "Divide and Conquer",

        "Linear Search": "Sequential Searching"

    }
