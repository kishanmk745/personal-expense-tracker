# Personal Expense Tracker and Financial Analytics

## Project Description
A Python-based expense management and financial analytics application designed to help students and individuals track daily expenses, analyze spending patterns, and monitor monthly and category budgets.

Developed as a **Samsung SIC Training Hackathon Project**.

## Technologies Used
- Python
- Streamlit
- Pandas
- NumPy
- Matplotlib
- Altair
- CSV & JSON

## Data Structures
- **Stack (`UndoStack`):** LIFO undo functionality for Add, Update, Delete, and Queue operations
- **Queue (`ExpenseQueue`):** FIFO pending expense staging and processing

## Algorithms
- **Merge Sort (`merge_sort`):** Divide-and-conquer sorting of expenses by amount (`O(n log n)`)
- **Linear Search (`linear_search`):** Sequential case-insensitive search across Transaction ID, Description, and Category

## Features
- Add, update, and delete expenses with input validation
- Daily, weekly, and monthly expenditure reports and trend charts
- NumPy-powered average daily expenditure calculation
- Category-wise and payment-method spending analysis (Matplotlib & Altair)
- Highest and lowest transaction insights
- Monthly and category-wise budget monitoring, savings tracking, and overspending alerts (`80%` warning & `100%` alert)
- Atomic CSV data storage (`data/expenses.csv`) and CSV export (`my_expenses.csv`)

## Project Structure
```text
Expense_Tracker/
│
├── app.py                  # Main Streamlit application and analytics dashboard
├── expense_manager.py      # CSV storage, validation, and CRUD operations
├── algorithms.py           # Custom Stack, Queue, Merge Sort, and Linear Search
├── seed_data.py            # Populates 55 sample transactions across multiple months
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
│
├── data/
│   ├── expenses.csv        # Persistent transaction records
│   └── budgets.json        # Persistent monthly and category budget limits
│
└── .venv/                  # Virtual environment