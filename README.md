# SwiftBank Premium Simulation

A sophisticated command-line banking system evolved with advanced financial features and a premium CLI interface.

## ✨ New Features

1.  **Multi-Account Management & Transfers**: 
    - Create multiple accounts (e.g., Savings, Checking, Business).
    - Seamlessly transfer funds between your internal accounts with real-time balance updates.
2.  **Spending Analytics & Categorization**:
    - Tag every transaction (e.g., Food, Rent, Salary).
    - View a categorized summary of your expenses to track spending habits.
3.  **Interest Accrual Simulation**:
    - Apply a compounded interest rate (default 5%) to your balance with a single command to simulate financial growth over time.

## 🎨 Premium CLI Experience
The system now uses **ANSI Color Schemes** to provide a visually rich and "live" dashboard experience directly in your terminal:
- **Green**: Successful transactions and positive balances.
- **Yellow**: Transaction amounts and history details.
- **Cyan**: Account types and headers.
- **Red/Fail**: Error messages and insufficient funds warnings.

## 🛠️ Enhanced Logic
- **Schema Evolution**: The SQLite database now supports `category` fields and `related_account_id` for relational mapping between transfers.
- **Transactional Integrity**: Transfers are atomic; if the deposit to the target account fails, the withdrawal from the source is rolled back (and vice-versa).
- **Relational Analytics**: SQL `GROUP BY` queries provide instant categorical spending reports.

## 🏃 How to Run
```powershell
python banking_system.py
```

---
*Created for portfolio demonstration.*
