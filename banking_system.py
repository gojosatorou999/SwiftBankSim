import sqlite3
from datetime import datetime
import sys

# ANSI Color Codes for "Premium" CLI look
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class BankingSystem:
    def __init__(self, db_name="bank.db"):
        self.db_name = db_name
        self.init_db()

    def init_db(self):
        """Initialize the database schema with multi-account and categorization support."""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            # Accounts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS accounts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    type TEXT DEFAULT 'General',
                    balance REAL DEFAULT 0.0
                )
            ''')
            # Transactions table with Category and Related Account (for transfers)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    account_id INTEGER,
                    type TEXT NOT NULL,
                    category TEXT DEFAULT 'Other',
                    amount REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    related_account_id INTEGER,
                    FOREIGN KEY (account_id) REFERENCES accounts (id)
                )
            ''')
            
            # Seed default accounts if empty
            cursor.execute("SELECT COUNT(*) FROM accounts")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO accounts (name, type, balance) VALUES (?, ?, ?)", ("Main Wallet", "Checking", 1000.0))
                cursor.execute("INSERT INTO accounts (name, type, balance) VALUES (?, ?, ?)", ("Rainy Day Fund", "Savings", 500.0))
            conn.commit()

    def get_accounts(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, type, balance FROM accounts")
            return cursor.fetchall()

    def add_account(self, name, acc_type):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO accounts (name, type, balance) VALUES (?, ?, ?)", (name, acc_type, 0.0))
            conn.commit()

    def get_balance(self, account_id):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT balance FROM accounts WHERE id = ?", (account_id,))
            result = cursor.fetchone()
            return result[0] if result else 0.0

    def deposit(self, account_id, amount, category="Income"):
        if amount <= 0: return False, "Amount must be positive."
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, account_id))
                cursor.execute(
                    "INSERT INTO transactions (account_id, type, category, amount, timestamp) VALUES (?, ?, ?, ?, ?)",
                    (account_id, "DEPOSIT", category, amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                )
                conn.commit()
                return True, f"Deposited ${amount:.2f} to category: {category}"
        except Exception as e: return False, str(e)

    def withdraw(self, account_id, amount, category="Expense"):
        if amount <= 0: return False, "Amount must be positive."
        if self.get_balance(account_id) < amount: return False, "Insufficient funds."
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, account_id))
                cursor.execute(
                    "INSERT INTO transactions (account_id, type, category, amount, timestamp) VALUES (?, ?, ?, ?, ?)",
                    (account_id, "WITHDRAWAL", category, amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                )
                conn.commit()
                return True, f"Withdrew ${amount:.2f} for {category}"
        except Exception as e: return False, str(e)

    def transfer(self, from_id, to_id, amount):
        if from_id == to_id: return False, "Cannot transfer to the same account."
        if amount <= 0: return False, "Amount must be positive."
        if self.get_balance(from_id) < amount: return False, "Insufficient funds."
        
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                # Subtract from source
                cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, from_id))
                cursor.execute(
                    "INSERT INTO transactions (account_id, type, category, amount, timestamp, related_account_id) VALUES (?, ?, ?, ?, ?, ?)",
                    (from_id, "TRANSFER_OUT", "Transfer", amount, timestamp, to_id)
                )
                # Add to destination
                cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, to_id))
                cursor.execute(
                    "INSERT INTO transactions (account_id, type, category, amount, timestamp, related_account_id) VALUES (?, ?, ?, ?, ?, ?)",
                    (to_id, "TRANSFER_IN", "Transfer", amount, timestamp, from_id)
                )
                conn.commit()
                return True, f"Transferred ${amount:.2f} successfully."
        except Exception as e: return False, str(e)

    def apply_interest(self, account_id, rate=0.05):
        """Simulate interest growth (Feature 3)."""
        balance = self.get_balance(account_id)
        interest_amount = balance * rate
        if interest_amount <= 0: return False, "No balance to apply interest to."
        
        return self.deposit(account_id, interest_amount, "Interest")

    def get_analytics(self, account_id):
        """Categorical spending summary."""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT category, SUM(amount) 
                FROM transactions 
                WHERE account_id = ? AND type = 'WITHDRAWAL' 
                GROUP BY category
            ''', (account_id,))
            return cursor.fetchall()

    def get_history(self, account_id):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT type, category, amount, timestamp FROM transactions WHERE account_id = ? ORDER BY id DESC LIMIT 10",
                (account_id,)
            )
            return cursor.fetchall()

def clear():
    print("\033[H\033[J") # ANSI clear

def main():
    bank = BankingSystem()
    active_account_id = 1
    
    while True:
        clear()
        accounts = {a[0]: {"name": a[1], "type": a[2], "balance": a[3]} for a in bank.get_accounts()}
        acc = accounts.get(active_account_id)
        
        print(f"{Colors.HEADER}{Colors.BOLD}=== SwiftBank Premium Dashboard ==={Colors.ENDC}")
        print(f"{Colors.CYAN}Account: {Colors.BOLD}{acc['name']} ({acc['type']}){Colors.ENDC}")
        print(f"{Colors.GREEN}Balance: ${Colors.BOLD}{acc['balance']:.2f}{Colors.ENDC}")
        print(f"{Colors.YELLOW}{'-' * 35}{Colors.ENDC}")
        
        print(f"{Colors.BOLD}1.{Colors.ENDC} Deposit Money      {Colors.BOLD}5.{Colors.ENDC} Transfer Funds")
        print(f"{Colors.BOLD}2.{Colors.ENDC} Withdraw Money     {Colors.BOLD}6.{Colors.ENDC} Spending Analytics")
        print(f"{Colors.BOLD}3.{Colors.ENDC} Add Interest (5%)  {Colors.BOLD}7.{Colors.ENDC} Switch/Add Account")
        print(f"{Colors.BOLD}4.{Colors.ENDC} View History       {Colors.BOLD}8.{Colors.ENDC} Exit")
        
        choice = input(f"\n{Colors.BLUE}Cmd > {Colors.ENDC}")
        
        if choice == '1':
            try:
                amt = float(input("Amount: "))
                cat = input("Category (Income/Gift/etc): ") or "Income"
                _, msg = bank.deposit(active_account_id, amt, cat)
                print(f"{Colors.GREEN}{msg}{Colors.ENDC}")
            except: print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
            input("\nEnter...")

        elif choice == '2':
            try:
                amt = float(input("Amount: "))
                cat = input("Category (Food/Rent/etc): ") or "Expense"
                success, msg = bank.withdraw(active_account_id, amt, cat)
                color = Colors.GREEN if success else Colors.FAIL
                print(f"{color}{msg}{Colors.ENDC}")
            except: print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
            input("\nEnter...")

        elif choice == '3':
            success, msg = bank.apply_interest(active_account_id)
            color = Colors.GREEN if success else Colors.FAIL
            print(f"{color}{msg}{Colors.ENDC}")
            input("\nEnter...")

        elif choice == '4':
            print(f"\n{Colors.BOLD}Recent Transactions:{Colors.ENDC}")
            for t_type, cat, amt, ts in bank.get_history(active_account_id):
                print(f"- {ts} | {Colors.CYAN}{t_type:12}{Colors.ENDC} | {cat:10} | {Colors.YELLOW}${amt:>8.2f}{Colors.ENDC}")
            input("\nEnter...")

        elif choice == '5':
            print("\nAvailable targets:")
            for aid, name, _, _ in bank.get_accounts():
                if aid != active_account_id: print(f"[{aid}] {name}")
            try:
                to_id = int(input("Target Account ID: "))
                amt = float(input("Amount to transfer: "))
                success, msg = bank.transfer(active_account_id, to_id, amt)
                color = Colors.GREEN if success else Colors.FAIL
                print(f"{color}{msg}{Colors.ENDC}")
            except: print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
            input("\nEnter...")

        elif choice == '6':
            analytics = bank.get_analytics(active_account_id)
            print(f"\n{Colors.BOLD}Spending Analytics (Withdrawals Only):{Colors.ENDC}")
            if not analytics: print("No spending data yet.")
            for cat, total in analytics:
                print(f"{cat:15} : {Colors.YELLOW}${total:>8.2f}{Colors.ENDC}")
            input("\nEnter...")

        elif choice == '7':
            print("\n1. Switch Account")
            print("2. Create New Account")
            sub = input("Choice: ")
            if sub == '1':
                for aid, name, _, _ in bank.get_accounts(): print(f"[{aid}] {name}")
                active_account_id = int(input("Select ID: "))
            elif sub == '2':
                name = input("Account Name: ")
                atype = input("Type (Savings/Checking): ")
                bank.add_account(name, atype)
            input("\nSuccess. Enter...")

        elif choice == '8':
            sys.exit()

if __name__ == "__main__":
    main()
