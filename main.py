import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, font
from datetime import datetime
import random
import math  # for gradient calculations

# ---------------------- Database Setup (unchanged) --------------------------
def init_db():
    conn = sqlite3.connect('banking.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS accounts
                 (acc_no INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  balance REAL DEFAULT 0.0,
                  created_date TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS transactions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  acc_no INTEGER,
                  type TEXT,
                  amount REAL,
                  date TEXT,
                  description TEXT,
                  FOREIGN KEY(acc_no) REFERENCES accounts(acc_no))''')
    conn.commit()
    conn.close()

def generate_acc_no():
    while True:
        acc_no = random.randint(100000, 999999)
        conn = sqlite3.connect('banking.db')
        c = conn.cursor()
        c.execute("SELECT acc_no FROM accounts WHERE acc_no=?", (acc_no,))
        if not c.fetchone():
            conn.close()
            return acc_no
        conn.close()

def create_account(name, initial_deposit):
    acc_no = generate_acc_no()
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect('banking.db')
    c = conn.cursor()
    c.execute("INSERT INTO accounts (acc_no, name, balance, created_date) VALUES (?, ?, ?, ?)",
              (acc_no, name, initial_deposit, date))
    c.execute("INSERT INTO transactions (acc_no, type, amount, date, description) VALUES (?, ?, ?, ?, ?)",
              (acc_no, 'deposit', initial_deposit, date, 'Initial deposit'))
    conn.commit()
    conn.close()
    return acc_no

def get_balance(acc_no):
    conn = sqlite3.connect('banking.db')
    c = conn.cursor()
    c.execute("SELECT balance FROM accounts WHERE acc_no=?", (acc_no,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else None

def update_balance(acc_no, amount, trans_type, description=""):
    conn = sqlite3.connect('banking.db')
    c = conn.cursor()
    c.execute("UPDATE accounts SET balance = balance + ? WHERE acc_no=?", (amount, acc_no))
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO transactions (acc_no, type, amount, date, description) VALUES (?, ?, ?, ?, ?)",
              (acc_no, trans_type, amount, date, description))
    conn.commit()
    conn.close()

def get_transactions(acc_no):
    conn = sqlite3.connect('banking.db')
    c = conn.cursor()
    c.execute("SELECT id, type, amount, date, description FROM transactions WHERE acc_no=? ORDER BY date DESC", (acc_no,))
    rows = c.fetchall()
    conn.close()
    return rows

def account_exists(acc_no):
    conn = sqlite3.connect('banking.db')
    c = conn.cursor()
    c.execute("SELECT acc_no FROM accounts WHERE acc_no=?", (acc_no,))
    row = c.fetchone()
    conn.close()
    return row is not None

# ---------------------- Enhanced GUI with Sidebar -------------------------
class ModernBankingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🏦 NeoBank – Smart Banking")
        self.root.geometry("1100x700")
        self.root.minsize(1000, 650)
        self.root.configure(bg='#f0f4fc')  # soft background

        # Set up custom fonts
        self.title_font = font.Font(family="Segoe UI", size=20, weight="bold")
        self.subtitle_font = font.Font(family="Segoe UI", size=12)
        self.button_font = font.Font(family="Segoe UI", size=11, weight="bold")
        self.entry_font = font.Font(family="Segoe UI", size=11)

        # Style for ttk widgets
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('TFrame', background='#f0f4fc')
        self.style.configure('TLabel', background='#f0f4fc', font=self.subtitle_font)
        self.style.configure('TButton', font=self.button_font, foreground='#ffffff', background='#2a6fdb')
        self.style.map('TButton', background=[('active', '#1e5bbf')])
        self.style.configure('TEntry', font=self.entry_font, fieldbackground='white', borderwidth=1, relief='solid')
        self.style.configure('Header.TLabel', font=self.title_font, foreground='#1a3a6b')
        self.style.configure('Sidebar.TFrame', background='#1a3a6b')
        self.style.configure('Sidebar.TButton', font=self.button_font, foreground='white', background='#1a3a6b')
        self.style.map('Sidebar.TButton', background=[('active', '#2a6fdb'), ('pressed', '#0f2a4a')])

        # Main container (full window)
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill='both', expand=True)

        # Create sidebar (left)
        self.sidebar = ttk.Frame(self.main_container, width=200, style='Sidebar.TFrame')
        self.sidebar.pack(side='left', fill='y', padx=0, pady=0)
        self.sidebar.pack_propagate(False)

        # Sidebar header
        tk.Label(self.sidebar, text="🏦 NeoBank", font=("Segoe UI", 18, "bold"), fg='white', bg='#1a3a6b').pack(pady=(30, 20))
        tk.Label(self.sidebar, text="Manage your finances", font=("Segoe UI", 10), fg='#aac4e0', bg='#1a3a6b').pack(pady=(0, 30))

        # Sidebar buttons (navigation)
        self.nav_buttons = {}
        nav_items = [
            ("Create Account", self.show_create),
            ("Deposit", self.show_deposit),
            ("Withdraw", self.show_withdraw),
            ("Balance", self.show_balance),
            ("Transfer", self.show_transfer),
            ("History", self.show_history)
        ]
        for text, command in nav_items:
            btn = tk.Button(self.sidebar, text=text, command=command,
                            font=("Segoe UI", 11, "bold"), fg='white', bg='#1a3a6b',
                            activebackground='#2a6fdb', activeforeground='white',
                            relief='flat', bd=0, anchor='w', padx=20, pady=12)
            btn.pack(fill='x', padx=10, pady=2)
            self.nav_buttons[text] = btn

        # Sidebar footer
        tk.Label(self.sidebar, text="v2.0", font=("Segoe UI", 9), fg='#aac4e0', bg='#1a3a6b').pack(side='bottom', pady=20)

        # Right content area (with a card-like frame)
        self.content_frame = ttk.Frame(self.main_container, relief='flat')
        self.content_frame.pack(side='left', fill='both', expand=True, padx=20, pady=20)

        # We'll store references to all sub-frames for each section
        self.sections = {}
        self.current_section = None

        # Build each section frame (but don't pack yet)
        self.build_create_section()
        self.build_deposit_section()
        self.build_withdraw_section()
        self.build_balance_section()
        self.build_transfer_section()
        self.build_history_section()

        # Show default section (Create)
        self.show_create()

        # Exit button on sidebar bottom (optional)
        tk.Button(self.sidebar, text="🚪 Exit", command=root.quit,
                  font=("Segoe UI", 10), fg='white', bg='#1a3a6b',
                  activebackground='#d32f2f', activeforeground='white',
                  relief='flat', bd=0, anchor='w', padx=20, pady=10).pack(side='bottom', fill='x', padx=10, pady=10)

    # ---------- Helper to switch sections ----------
    def switch_section(self, section_name):
        if self.current_section:
            self.current_section.pack_forget()
        section = self.sections[section_name]
        section.pack(fill='both', expand=True)
        self.current_section = section

    # ---------- Build each section ----------
    def build_create_section(self):
        frame = ttk.Frame(self.content_frame)
        self.sections['create'] = frame

        tk.Label(frame, text="✨ Create New Account", font=("Segoe UI", 18, "bold"), fg='#1a3a6b', bg='#f0f4fc').pack(pady=(10, 20))

        form_frame = ttk.Frame(frame)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Full Name:", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.entry_name = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_name.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(form_frame, text="Initial Deposit (₹):", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=1, column=0, sticky='e', padx=10, pady=10)
        self.entry_deposit = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_deposit.grid(row=1, column=1, padx=10, pady=10)

        btn = tk.Button(frame, text="Create Account", command=self.create_account_action,
                        font=("Segoe UI", 12, "bold"), fg='white', bg='#2a6fdb',
                        activebackground='#1e5bbf', relief='flat', padx=20, pady=8)
        btn.pack(pady=20)

        self.lbl_create_result = tk.Label(frame, text="", font=("Segoe UI", 12), bg='#f0f4fc', fg='green')
        self.lbl_create_result.pack()

    def build_deposit_section(self):
        frame = ttk.Frame(self.content_frame)
        self.sections['deposit'] = frame

        tk.Label(frame, text="💰 Deposit Money", font=("Segoe UI", 18, "bold"), fg='#1a3a6b', bg='#f0f4fc').pack(pady=(10, 20))

        form_frame = ttk.Frame(frame)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Account Number:", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.entry_dep_acc = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_dep_acc.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(form_frame, text="Amount (₹):", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=1, column=0, sticky='e', padx=10, pady=10)
        self.entry_dep_amount = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_dep_amount.grid(row=1, column=1, padx=10, pady=10)

        btn = tk.Button(frame, text="Deposit", command=self.deposit_action,
                        font=("Segoe UI", 12, "bold"), fg='white', bg='#2a6fdb',
                        activebackground='#1e5bbf', relief='flat', padx=20, pady=8)
        btn.pack(pady=20)

        self.lbl_dep_result = tk.Label(frame, text="", font=("Segoe UI", 12), bg='#f0f4fc', fg='green')
        self.lbl_dep_result.pack()

    def build_withdraw_section(self):
        frame = ttk.Frame(self.content_frame)
        self.sections['withdraw'] = frame

        tk.Label(frame, text="💸 Withdraw Money", font=("Segoe UI", 18, "bold"), fg='#1a3a6b', bg='#f0f4fc').pack(pady=(10, 20))

        form_frame = ttk.Frame(frame)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Account Number:", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.entry_wd_acc = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_wd_acc.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(form_frame, text="Amount (₹):", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=1, column=0, sticky='e', padx=10, pady=10)
        self.entry_wd_amount = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_wd_amount.grid(row=1, column=1, padx=10, pady=10)

        btn = tk.Button(frame, text="Withdraw", command=self.withdraw_action,
                        font=("Segoe UI", 12, "bold"), fg='white', bg='#d32f2f',
                        activebackground='#b71c1c', relief='flat', padx=20, pady=8)
        btn.pack(pady=20)

        self.lbl_wd_result = tk.Label(frame, text="", font=("Segoe UI", 12), bg='#f0f4fc', fg='green')
        self.lbl_wd_result.pack()

    def build_balance_section(self):
        frame = ttk.Frame(self.content_frame)
        self.sections['balance'] = frame

        tk.Label(frame, text="📊 Check Balance", font=("Segoe UI", 18, "bold"), fg='#1a3a6b', bg='#f0f4fc').pack(pady=(10, 20))

        form_frame = ttk.Frame(frame)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Account Number:", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.entry_bal_acc = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_bal_acc.grid(row=0, column=1, padx=10, pady=10)

        btn = tk.Button(frame, text="Get Balance", command=self.balance_action,
                        font=("Segoe UI", 12, "bold"), fg='white', bg='#2a6fdb',
                        activebackground='#1e5bbf', relief='flat', padx=20, pady=8)
        btn.pack(pady=20)

        self.lbl_bal_result = tk.Label(frame, text="", font=("Segoe UI", 14, "bold"), bg='#f0f4fc', fg='#1a3a6b')
        self.lbl_bal_result.pack()

    def build_transfer_section(self):
        frame = ttk.Frame(self.content_frame)
        self.sections['transfer'] = frame

        tk.Label(frame, text="🔄 Transfer Funds", font=("Segoe UI", 18, "bold"), fg='#1a3a6b', bg='#f0f4fc').pack(pady=(10, 20))

        form_frame = ttk.Frame(frame)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="From Account:", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.entry_from_acc = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_from_acc.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(form_frame, text="To Account:", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=1, column=0, sticky='e', padx=10, pady=10)
        self.entry_to_acc = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_to_acc.grid(row=1, column=1, padx=10, pady=10)

        tk.Label(form_frame, text="Amount (₹):", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=2, column=0, sticky='e', padx=10, pady=10)
        self.entry_transfer_amount = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_transfer_amount.grid(row=2, column=1, padx=10, pady=10)

        btn = tk.Button(frame, text="Transfer", command=self.transfer_action,
                        font=("Segoe UI", 12, "bold"), fg='white', bg='#2a6fdb',
                        activebackground='#1e5bbf', relief='flat', padx=20, pady=8)
        btn.pack(pady=20)

        self.lbl_transfer_result = tk.Label(frame, text="", font=("Segoe UI", 12), bg='#f0f4fc', fg='green')
        self.lbl_transfer_result.pack()

    def build_history_section(self):
        frame = ttk.Frame(self.content_frame)
        self.sections['history'] = frame

        tk.Label(frame, text="📜 Transaction History", font=("Segoe UI", 18, "bold"), fg='#1a3a6b', bg='#f0f4fc').pack(pady=(10, 20))

        form_frame = ttk.Frame(frame)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Account Number:", font=("Segoe UI", 12), bg='#f0f4fc').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.entry_hist_acc = ttk.Entry(form_frame, width=30, font=self.entry_font)
        self.entry_hist_acc.grid(row=0, column=1, padx=10, pady=10)

        btn = tk.Button(form_frame, text="Show History", command=self.history_action,
                        font=("Segoe UI", 12, "bold"), fg='white', bg='#2a6fdb',
                        activebackground='#1e5bbf', relief='flat', padx=20, pady=8)
        btn.grid(row=0, column=2, padx=20)

        # Treeview with scrollbar
        tree_frame = ttk.Frame(frame)
        tree_frame.pack(fill='both', expand=True, pady=10)

        self.tree = ttk.Treeview(tree_frame, columns=('ID', 'Type', 'Amount', 'Date', 'Description'),
                                 show='headings', height=15)
        self.tree.heading('ID', text='ID')
        self.tree.heading('Type', text='Type')
        self.tree.heading('Amount', text='Amount (₹)')
        self.tree.heading('Date', text='Date')
        self.tree.heading('Description', text='Description')
        self.tree.column('ID', width=50)
        self.tree.column('Type', width=100)
        self.tree.column('Amount', width=120)
        self.tree.column('Date', width=180)
        self.tree.column('Description', width=250)

        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

    # ---------- Navigation methods ----------
    def show_create(self):
        self.switch_section('create')
    def show_deposit(self):
        self.switch_section('deposit')
    def show_withdraw(self):
        self.switch_section('withdraw')
    def show_balance(self):
        self.switch_section('balance')
    def show_transfer(self):
        self.switch_section('transfer')
    def show_history(self):
        self.switch_section('history')

    # ---------- Action methods (same logic as before, but with enhanced feedback) ----------
    def create_account_action(self):
        name = self.entry_name.get().strip()
        deposit_str = self.entry_deposit.get().strip()
        if not name:
            messagebox.showerror("Error", "Name cannot be empty")
            return
        try:
            deposit = float(deposit_str)
            if deposit < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid deposit amount.")
            return
        acc_no = create_account(name, deposit)
        self.lbl_create_result.config(text=f"✅ Account created!\nAccount Number: {acc_no}", fg='green')
        self.entry_name.delete(0, tk.END)
        self.entry_deposit.delete(0, tk.END)

    def deposit_action(self):
        acc_str = self.entry_dep_acc.get().strip()
        amt_str = self.entry_dep_amount.get().strip()
        if not acc_str or not amt_str:
            messagebox.showerror("Error", "All fields required")
            return
        try:
            acc_no = int(acc_str)
            amount = float(amt_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid input")
            return
        if not account_exists(acc_no):
            messagebox.showerror("Error", "Account not found")
            return
        update_balance(acc_no, amount, 'deposit', 'Deposit')
        self.lbl_dep_result.config(text=f"✅ Deposited ₹{amount:.2f} successfully", fg='green')
        self.entry_dep_acc.delete(0, tk.END)
        self.entry_dep_amount.delete(0, tk.END)

    def withdraw_action(self):
        acc_str = self.entry_wd_acc.get().strip()
        amt_str = self.entry_wd_amount.get().strip()
        if not acc_str or not amt_str:
            messagebox.showerror("Error", "All fields required")
            return
        try:
            acc_no = int(acc_str)
            amount = float(amt_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid input")
            return
        if not account_exists(acc_no):
            messagebox.showerror("Error", "Account not found")
            return
        balance = get_balance(acc_no)
        if amount > balance:
            messagebox.showerror("Error", f"Insufficient balance! Available: ₹{balance:.2f}")
            return
        update_balance(acc_no, -amount, 'withdraw', 'Withdrawal')
        self.lbl_wd_result.config(text=f"✅ Withdrew ₹{amount:.2f} successfully", fg='green')
        self.entry_wd_acc.delete(0, tk.END)
        self.entry_wd_amount.delete(0, tk.END)

    def balance_action(self):
        acc_str = self.entry_bal_acc.get().strip()
        if not acc_str:
            messagebox.showerror("Error", "Enter account number")
            return
        try:
            acc_no = int(acc_str)
        except ValueError:
            messagebox.showerror("Error", "Invalid account number")
            return
        balance = get_balance(acc_no)
        if balance is None:
            self.lbl_bal_result.config(text="❌ Account not found", fg='red')
        else:
            self.lbl_bal_result.config(text=f"💰 Balance: ₹{balance:.2f}", fg='#1a3a6b')
        self.entry_bal_acc.delete(0, tk.END)

    def transfer_action(self):
        from_acc_str = self.entry_from_acc.get().strip()
        to_acc_str = self.entry_to_acc.get().strip()
        amt_str = self.entry_transfer_amount.get().strip()
        if not from_acc_str or not to_acc_str or not amt_str:
            messagebox.showerror("Error", "All fields required")
            return
        try:
            from_acc = int(from_acc_str)
            to_acc = int(to_acc_str)
            amount = float(amt_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid input")
            return
        if from_acc == to_acc:
            messagebox.showerror("Error", "Cannot transfer to same account")
            return
        if not account_exists(from_acc) or not account_exists(to_acc):
            messagebox.showerror("Error", "One or both accounts not found")
            return
        balance = get_balance(from_acc)
        if amount > balance:
            messagebox.showerror("Error", f"Insufficient balance! Available: ₹{balance:.2f}")
            return
        update_balance(from_acc, -amount, 'transfer', f'Transfer to {to_acc}')
        update_balance(to_acc, amount, 'transfer', f'Transfer from {from_acc}')
        self.lbl_transfer_result.config(text=f"✅ Transferred ₹{amount:.2f} from {from_acc} to {to_acc}", fg='green')
        self.entry_from_acc.delete(0, tk.END)
        self.entry_to_acc.delete(0, tk.END)
        self.entry_transfer_amount.delete(0, tk.END)

    def history_action(self):
        acc_str = self.entry_hist_acc.get().strip()
        if not acc_str:
            messagebox.showerror("Error", "Enter account number")
            return
        try:
            acc_no = int(acc_str)
        except ValueError:
            messagebox.showerror("Error", "Invalid account number")
            return
        if not account_exists(acc_no):
            messagebox.showerror("Error", "Account not found")
            return
        for item in self.tree.get_children():
            self.tree.delete(item)
        rows = get_transactions(acc_no)
        for row in rows:
            self.tree.insert('', 'end', values=row)
        self.entry_hist_acc.delete(0, tk.END)

# ---------------------- Main ------------------------------------
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = ModernBankingApp(root)
    root.mainloop()
