import sqlite3
from datetime import datetime
import sys

class BankingSystem:
    def __init__(self, db_name="bank.db"):
        self.db_name = db_name
        self.init_db()

    def init_db(self):
        """Initialize the database schema."""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            # Create accounts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS accounts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    balance REAL DEFAULT 0.0
                )
            ''')
            # Create transactions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    account_id INTEGER,
                    type TEXT NOT NULL,
                    amount REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (account_id) REFERENCES accounts (id)
                )
            ''')
            
            # Check if a default account exists
            cursor.execute("SELECT COUNT(*) FROM accounts")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO accounts (name, balance) VALUES (?, ?)", ("Default User", 0.0))
            conn.commit()

    def get_balance(self, account_id=1):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT balance FROM accounts WHERE id = ?", (account_id,))
            result = cursor.fetchone()
            return result[0] if result else 0.0

    def deposit(self, amount, account_id=1):
        if amount <= 0:
            return False, "Deposit amount must be positive."
        
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                # Update balance
                cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, account_id))
                # Log transaction
                cursor.execute(
                    "INSERT INTO transactions (account_id, type, amount, timestamp) VALUES (?, ?, ?, ?)",
                    (account_id, "DEPOSIT", amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                )
                conn.commit()
                return True, f"Successfully deposited ${amount:.2f}"
        except Exception as e:
            return False, str(e)

    def withdraw(self, amount, account_id=1):
        if amount <= 0:
            return False, "Withdrawal amount must be positive."
        
        current_balance = self.get_balance(account_id)
        if amount > current_balance:
            return False, "Insufficient funds."

        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                # Update balance
                cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, account_id))
                # Log transaction
                cursor.execute(
                    "INSERT INTO transactions (account_id, type, amount, timestamp) VALUES (?, ?, ?, ?)",
                    (account_id, "WITHDRAWAL", amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                )
                conn.commit()
                return True, f"Successfully withdrew ${amount:.2f}"
        except Exception as e:
            return False, str(e)

    def get_history(self, account_id=1):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT type, amount, timestamp FROM transactions WHERE account_id = ? ORDER BY id DESC",
                (account_id,)
            )
            return cursor.fetchall()

def clear_screen():
    print("\n" * 5)

def main():
    bank = BankingSystem()
    
    while True:
        clear_screen()
        print("=== SwiftBank Simulation ===")
        print(f"Current Balance: ${bank.get_balance():.2f}")
        print("-" * 25)
        print("1. Deposit Money")
        print("2. Withdraw Money")
        print("3. View Transaction History")
        print("4. Exit")
        
        choice = input("\nSelect an option (1-4): ")
        
        if choice == '1':
            try:
                amt = float(input("Enter amount to deposit: "))
                success, msg = bank.deposit(amt)
                print(msg)
            except ValueError:
                print("Invalid input. Please enter a number.")
            input("\nPress Enter to continue...")
            
        elif choice == '2':
            try:
                amt = float(input("Enter amount to withdraw: "))
                success, msg = bank.withdraw(amt)
                print(msg)
            except ValueError:
                print("Invalid input. Please enter a number.")
            input("\nPress Enter to continue...")
            
        elif choice == '3':
            history = bank.get_history()
            print("\n--- Transaction History ---")
            if not history:
                print("No transactions yet.")
            for t_type, ramt, timestamp in history:
                print(f"[{timestamp}] {t_type}: ${ramt:.2f}")
            input("\nPress Enter to continue...")
            
        elif choice == '4':
            print("Thank you for using SwiftBank!")
            sys.exit()
            
        else:
            print("Invalid choice. Try again.")
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
