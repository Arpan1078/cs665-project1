CREATE TABLE IF NOT EXISTS ZipCodes (
    zip_code VARCHAR(9) PRIMARY KEY,
    city TEXT NOT NULL,
    state CHAR(2) NOT NULL
);

CREATE TABLE IF NOT EXISTS Login (
    username TEXT PRIMARY KEY,
    password TEXT NOT NULL,
    user_type TEXT NOT NULL,
    signup_date DATETIME
);

CREATE TABLE IF NOT EXISTS Branches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    street TEXT NOT NULL,
    apt TEXT,
    zip_code TEXT,
    phone_number TEXT,
    FOREIGN KEY (zip_code) REFERENCES ZipCodes(zip_code)
);

CREATE TABLE IF NOT EXISTS Bankers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    gender TEXT,
    branch_id INTEGER,
    banker_type TEXT NOT NULL,
    email TEXT, 
    phone_number TEXT,
    username TEXT UNIQUE NOT NULL,
    FOREIGN KEY (username) REFERENCES Login(username),
    FOREIGN KEY (branch_id) REFERENCES Branches(id)
);

CREATE TABLE IF NOT EXISTS Customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    dob DATE,
    ssn TEXT NOT NULL, 
    email TEXT NOT NULL,
    phone_number TEXT NOT NULL,
    street TEXT NOT NULL,
    apt TEXT,
    zip_code TEXT NOT NULL,
    banker_id INTEGER,
    username TEXT UNIQUE NOT NULL,
    FOREIGN KEY (username) REFERENCES Login(username),
    FOREIGN KEY (zip_code) REFERENCES ZipCodes(zip_code),
    FOREIGN KEY (banker_id) REFERENCES Bankers(id)
);

CREATE TABLE IF NOT EXISTS Accounts (
    account_number INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    opening_date DATETIME NOT NULL,
    balance REAL NOT NULL DEFAULT 0.00 CHECK (balance >= 0), -- not allowing overdrafts for now
    status TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES Customers(id)
);

CREATE TABLE IF NOT EXISTS Cards (
    card_number VARCHAR(16) PRIMARY KEY,
    account_number INTEGER NOT NULL,
    type TEXT NOT NULL,
    expiry_date DATE NOT NULL,
    cvv VARCHAR(4) NOT NULL,
    FOREIGN KEY (account_number) REFERENCES Accounts(account_number)
);

CREATE TABLE IF NOT EXISTS Transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_account INTEGER,
    to_account INTEGER,
    tx_time DATETIME NOT NULL,
    amount REAL NOT NULL,
    status TEXT NOT NULL,
    description TEXT,
    FOREIGN KEY (to_account) REFERENCES Accounts(account_number),
    FOREIGN KEY (from_account) REFERENCES Accounts(account_number)
);

PRAGMA foreign_keys = ON;