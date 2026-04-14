# SwiftBank Simulation

A simple, robust command-line banking system built with **Python** and **SQLite**. This system allows users to manage their finances with persistent storage, ensuring that transaction data and balances are saved across sessions.

## 🚀 Features

- **Deposit Money**: Instantly add funds to your account.
- **Withdraw Money**: Securely remove funds with balance validation.
- **Balance Tracking**: Real-time balance updates stored in an SQLite database.
- **Transaction History**: Comprehensive logs of every deposit and withdrawal with timestamps.

## 🛠️ Transaction Logic

The system follows a strict ACID (Atomicity, Consistency, Isolation, Durability) approach to ensure data integrity:

1. **SQLite Backend**: All data is stored in `bank.db`.
2. **Atomic Updates**: Deposits and withdrawals are performed within SQL transactions. If an update fails, the balance remains unchanged.
3. **Validation**:
   - **Non-negative Inputs**: The system rejects negative or zero amounts for both deposits and withdrawals.
   - **Overdraft Protection**: Withdrawals are only permitted if the current balance is greater than or equal to the requested amount.
4. **Relational Mapping**: Transactions are linked to user accounts via a Foreign Key (`account_id`), allowing for future scalability (e.g., multiple accounts).

## 🏃 How to Run

1. Make sure you have Python 3.x installed.
2. Clone the repository.
3. Run the script:
   ```bash
   python banking_system.py
   ```

## 📂 Project Structure

- `banking_system.py`: The main application logic and CLI.
- `bank.db`: The SQLite database (generated on first run).
- `README.md`: Project documentation.

---
*Created for portfolio demonstration.*
