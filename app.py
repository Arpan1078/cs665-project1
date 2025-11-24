import sys
import sqlite3
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from helpers import db_connection, login_required, card_check, validate_password
from datetime import datetime
from schwifty import IBAN
import re
import random

app = Flask(__name__, static_folder="frontend/dist", static_url_path='/')
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)
CORS(app) # allows React to communicate w/ Flask

#for index page statistics
@app.route("/api/stats")
def get_stats():
    conn = db_connection()
    cursor = conn.cursor()

    stats = {}
    stats["customers"] = cursor.execute("SELECT COUNT(*) FROM Customers").fetchone()[0]
    stats["branches"] = cursor.execute("SELECT COUNT(*) FROM Branches").fetchone()[0]
    stats["bankers"] = cursor.execute("SELECT COUNT(*) FROM Bankers").fetchone()[0]
    stats["transactions"] = cursor.execute("SELECT COUNT(*) FROM Transactions").fetchone()[0]
    stats["holdings"] = cursor.execute("SELECT SUM(balance) FROM Accounts").fetchone()[0] or 0

    conn.close()
    return jsonify(stats)

#returns branches and bankers for selection during registration
@app.route("/api/setup")
def setup_info():
    conn = db_connection()
    cursor = conn.cursor()
    
    branches = cursor.execute("""SELECT id, street, city, state FROM Branches
                              INNER JOIN ZipCodes 
                              ON Branches.zip_code = ZipCodes.zip_code""").fetchall()
    bankers = cursor.execute("SELECT id, first_name, last_name, branch_id FROM Bankers").fetchall()
    conn.close()
    
    return jsonify({"branches": [dict(row) for row in branches], 
                    "bankers": [dict(row) for row in bankers]})


@app.route("/api/register", methods = ["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    confirmation = data.get("password_confirmation")
    first_name = data.get("first_name")
    last_name = data.get("last_name")
    dob = data.get("date_of_birth")
    email = data.get("email")
    phone = data.get("phone_number")
    ssn = data.get("ssn")
    street = data.get("street")
    apt = data.get("apt")
    city = data.get("city")
    state = data.get("state")
    zipcode = data.get("zip_code")
    banker_id = data.get("banker_id")
    
    #validating password and username (no database checking yet)
    if " " in password or " " in username:
        return jsonify({"success": False, "message": "Username/password may not contain spaces"}), 400
    if len(username) < 4:
        return jsonify({"success": False, "message": "Username must be at least 4 characters"}), 400
    elif len(username) > 20:
        return jsonify({"success": False, "message": "Username must be at most 20 characters"}), 400
    
    (valid_password, message) = validate_password(password) 
    if not valid_password:
        return jsonify({"success": False, "message": message}), 400
    elif password!=confirmation:
        return jsonify({"success": False, "message": "Passwords don't match"}), 400
    
    #validating email
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
        return jsonify({"success": False, "message": "Invalid email"}), 400
    
    phone= phone.replace(' ','').replace('-', '').replace('.','')
    if len(phone)!=10 or not phone.isdigit():
        return jsonify({"success": False, "message": "Invalid phone number"}), 400
    
    ssn = ssn.replace('-','').replace('.','').replace(' ','')
    if len(ssn)!=9 or not ssn.isdigit():
        return jsonify({"success": False, "message": "Invalid social security number"}), 400
    
    #validating dob: must be at least 18 for account
    dob_num = dob.replace('/','').replace('-','') 
    if len(dob_num)!=8 or not dob_num.isdigit():
        return jsonify({"success": False, "message": "Invalid date of birth"}), 400
    try:
        date_diff = datetime.now() - datetime(int(dob_num[:4]), int(dob_num[4:6]), int(dob_num[-2:]), 0, 0, 0)
        #00:00:00 handles edge case of user's 18th birthday being the current day
        if (date_diff.days/365.25) < 18:
            return jsonify({"success": False, "message": "User must be at least 18 years old to open account"}), 400
    except:
        return jsonify({"success": False, "message": "Invalid date"}), 400
    
    if len(street) < 5 and not any(c in street for c in [' ','-']):
        return jsonify({"success": False, "message": "Invalid street in address"}), 400
    
    if len(city) < 2:
        return jsonify({"success": False, "message": "Invalid city in address"}), 400
    
    if len(state) != 2 or not state.isalpha():
        return jsonify({"success": False, "message": "Invalid state abbreviation in address"}), 400
    
    if not re.match(r"^[0-9]{5}(-[0-9]{4})?$", zipcode):
        return jsonify({"success": False, "message": "Invalid ZIP Code"}), 400
    if '-' in zipcode:
        zipcode=zipcode.split('-')[0] #these ZIP+4 codes aren't stored since they'd cause redundancies in ZipCodes table
    
    conn = db_connection()
    cursor = conn.cursor()
    try:
        if cursor.execute("SELECT * FROM Login WHERE username = ?", (username,)).fetchone():
            return jsonify({"success": False, "message": "Username already taken" })
    
        hash = generate_password_hash(password)
        cursor.execute("""INSERT INTO Login (username, password, user_type, signup_date)
                       VALUES (?,?,'customer',datetime('now'))""", (username, hash)) 
        
        #inserting zip code entry into database if not exists (this asssumes the user input is correct) 
        if not cursor.execute("SELECT zip_code FROM ZipCodes WHERE zip_code = ?",(zipcode,)).fetchone():
            cursor.execute("INSERT INTO ZipCodes (zip_code, city, state) VALUES (?,?,?)",(zipcode,city, state))
        
        #creating bank account
        cursor.execute("""INSERT INTO Customers
        (first_name, last_name, dob, ssn, email, phone_number, street, apt, zip_code, banker_id, username)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?)""", 
                       (first_name, last_name, dob, ssn, email, phone, street, apt, zipcode, banker_id, username))
        
        
        conn.commit()
        return jsonify({"success": True})
    except Exception as ex:
        return jsonify({"success": False, "message": str(ex)}), 500
    finally:
        conn.close()

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    conn = db_connection()
    cursor = conn.cursor()
    user = conn.execute("SELECT * FROM Login WHERE username = ?", (username,)).fetchone()
    conn.close()

    if user and check_password_hash(user["password"], password):
        session["user_id"] = user["username"]
        return jsonify({"success": True, "username": user["username"]}), 200

    return jsonify({"success": False, "message": "Invalid credentials"}), 401


@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success": True})


@app.route("/api/open", methods=["POST"])
@login_required
def open_account():
    username = session.get("user_id")
    data = request.get_json()
    request_card = data.get("request_card")

    conn = db_connection()
    cursor = conn.cursor()

    try:
        customer = cursor.execute("SELECT id FROM Customers WHERE username = ?", (username,)).fetchone()
        if not customer: 
            raise ValueError("Customer not found")
        customer_id = customer["id"]

        cursor.execute("BEGIN TRANSACTION")
        
        #for simplification and security, the account number is 10 digits and generated randomly
        new_acc= random.randint(1000000000, 9999999999)
        while cursor.execute("SELECT * FROM Accounts WHERE account_number = ?", (new_acc,)).fetchone():
            new_acc = random.randint(1000000000, 9999999999)
        
        cursor.execute("""INSERT INTO Accounts 
                       (account_number, customer_id, opening_date, balance, status)
                       VALUES (?, ?, datetime('now'), ?, 'open')""", 
                       (new_acc, customer_id, 0))

        #generate card if selected
        if request_card:
            #random dummy VISA card info
            card_num = "4" + "".join([str(random.randint(0, 9)) for _ in range(15)])
            cvv = "".join([str(random.randint(0, 9)) for _ in range(3)])
            year = (datetime.now().year + random.randint(2,5)) % 100
            month = random.randint(1, 12)
            expiry = f"{month:02}/{year}"
            
            cursor.execute("""
                INSERT INTO Cards (card_number, account_number, type, expiry_date, cvv)
                VALUES (?, ?, 'debit', ?, ?)
            """, (card_num, new_acc, expiry, cvv))

        conn.commit()
        return jsonify({"success": True, "account_number": new_acc})

    except Exception as ex:
        conn.rollback()
        return jsonify({"success": False, "message": str(ex)}), 500
    finally:
        conn.close()


#details for default values for update form
@app.route("/api/profile/info")
@login_required
def profile_info():
    username = session.get("user_id")
    conn = db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""SELECT c.first_name, c.last_name, c.dob, c.email, c.phone_number, 
                   c.street, c.apt, c.zip_code, z.city, z.state FROM Customers c
        LEFT JOIN ZipCodes z ON c.zip_code = z.zip_code WHERE c.username = ?""", 
        (username,))
    
    user = cursor.fetchone()
    conn.close()
    
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    return jsonify({"success": True, "data": dict(user)}), 200


@app.route("/api/profile/update", methods = ["POST"])
@login_required
#note: only values that change can be edited, like address and contact info but not SSN, DOB, etc
#this fn only updates personal info, NOT login details, those are managed by update_login()
#not allowing changes to assigned banker/branch from this route, option TBD
def update_profile():
    username = session.get("user_id")
    data = request.get_json()
    
    first_name = data.get("first_name")
    last_name = data.get("last_name")
    email = data.get("email")
    phone = data.get("phone_number")
    street = data.get("street")
    apt = data.get("apt")
    city = data.get("city")
    state = data.get("state")
    zipcode = data.get("zip_code")
 
    #note: the form will be pre-filled with existing info already
    #it's much easier to statically update all fields at once instead of writing a dynamic query
    #any fields unmodified will remain the same (replaced w/ the same value)
    
    if not all([first_name, last_name, email, phone, street, zipcode, city, state]): #apt optional
        return jsonify({"success": False, "message": "Missing required fields"}), 400
    
    if  not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
        return jsonify({"success": False, "message": "Invalid email"}), 400
    
    phone= phone.replace(' ','').replace('-', '').replace('.','')
    if len(phone)!=10 or not phone.isdigit():
        return jsonify({"success": False, "message": "Invalid phone number"}), 400
    
    if len(street) < 5 and not any(c in street for c in [' ','-']):
        return jsonify({"success": False, "message": "Invalid street in address"}), 400
        
    if len(city) < 2:
        return jsonify({"success": False, "message": "Invalid city in address"}), 400

    if len(state) != 2 or not state.isalpha():
        return jsonify({"success": False, "message": "Invalid state abbreviation in address"}), 400
    
    if not re.match(r"^[0-9]{5}(-[0-9]{4})?$", zipcode):
        return jsonify({"success": False, "message": "Invalid ZIP Code"}), 400
    if '-' in zipcode:
        zipcode=zipcode.split('-')[0]
    
    conn = db_connection()
    cursor = conn.cursor()
    
    existing_zip = cursor.execute("SELECT zip_code FROM ZipCodes WHERE zip_code = ?", (zipcode,)).fetchone()
    if not existing_zip:
        cursor.execute("INSERT INTO ZipCodes (zip_code, city, state) VALUES (?, ?, ?)", (zipcode, city, state))
    else: #update is useful for when cities may be renamed/moved/expanded/created
        cursor.execute("UPDATE ZipCodes SET city = ?, state = ? WHERE zip_code = ?", (city, state, zipcode))
        
    try:
        cursor.execute("""
            UPDATE Customers SET first_name=?, last_name =?, email=?, phone_number=?, street=?, apt=?, zip_code=?
            WHERE username=?""", 
            (first_name, last_name, email, phone, street, apt, zipcode, username))
        
        conn.commit()
        return jsonify({"success": True, "message": "Profile updated"})
    
    except Exception as ex:
        conn.rollback()
        return jsonify({"success": False, "message": f"Updated failed, {str(ex)}"}), 500
    finally:
        conn.close()

#fetching user data for dashboard
@app.route("/api/dashboard")
@login_required
def user_dashboard():
    current_username = session.get("user_id")
    conn = db_connection()
    cursor = conn.cursor()

    #get customer ID using username
    cursor.execute("""SELECT id, first_name, last_name FROM Customers
                   INNER JOIN Login ON Customers.username = Login.username
                   WHERE Login.username = ?""", (current_username,))

    customer = cursor.fetchone()
    if not customer: return jsonify({"error": "Customer with this username not found"}), 404

    customer_id = customer["id"]
    accounts = cursor.execute("SELECT * FROM Accounts WHERE customer_id = ?", (customer_id, )).fetchall()

    txs = cursor.execute("""SELECT t.*, a.account_number FROM Transactions t
                          INNER JOIN Accounts a ON (t.from_account = a.account_number OR a.account_number = t.to_account)
                         WHERE a.customer_id = ?
                         ORDER BY t.tx_time DESC LIMIT 10""", (customer_id,)).fetchall()

    #bad practice to show CVV, so excluded from  query
    cards = cursor.execute("""SELECT card_number, type, expiry_date, account_number FROM Cards
                           WHERE account_number IN
                           (SELECT account_number FROM Accounts WHERE customer_id = ?)""", (customer_id, )).fetchall()
    conn.close()

    return jsonify({"name": f"{customer['first_name']} {customer['last_name']}",
                    "accounts": [dict(row) for row in accounts],
                    "transactions": [dict(row) for row in txs],
                    "cards": [dict(row) for row in cards],
                    })

@app.route("/api/transfer", methods = ["POST"])
@login_required
def transfer():
    data = request.get_json()
    type = data.get("action") #dep, withdraw, or transfer
    amt = float(data.get("amount"))

    if amt <= 0: return jsonify({"success": False, "message": "Transaction amount must be more than $0"}), 400


    internal_acct = data.get("internal_account_id")
    target_acct = data.get("target_account_id")
    method = data.get("method")
    desc = data.get("memo")
    ext_number = data.get("external_number")
    cvv = data.get("cvv")
    expiry = data.get("expiry")

    if type in ["deposit", "withdraw"]:
        if method == "card":
            if card_check(ext_number)=="INVALID":
                return jsonify({"success": False, "message": "Invalid card number"}), 400
            if not cvv.isnumeric() or not (len(cvv)==3 or len(cvv)==4):
                return jsonify({"success": False, "message": "Invalid CVV"}), 400
            if len(expiry)!=4 and len(expiry)!=5:
                return jsonify({"success": False, "message": "Invalid expiry date"}), 400
            month = int(expiry[:2])
            year = int(expiry[-2:])
            
            current_year = int(str(datetime.now().year)[-2:])
            
            if current_year > year or (current_year == year and datetime.now().month > month):
                return jsonify({"success": False, "message": "Card seems to be expired already"}), 400

        elif method == "bank":
            try:
                IBAN(ext_number)
            except:
                return jsonify({"success": False, "message": "Invalid IBAN"}), 400

    conn = db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN TRANSACTION")

        if type == "transfer": #in between accounts
            if str(internal_acct) == str(target_acct):
                raise ValueError("Cannot transfer to the same account")
            try:
                source = cursor.execute("SELECT balance FROM Accounts WHERE account_number = ?",
                                        (internal_acct,)).fetchone()
                if not source:
                    raise ValueError("Specified account doesn't exist")
                if source["balance"] < amt:
                    raise ValueError("Insufficient balance")

                dst = cursor.execute("SELECT * FROM Accounts where account_number = ?", (target_acct,)).fetchone()
                if not dst:
                    raise ValueError("Destination account doesn't exist")

                cursor.execute("UPDATE Accounts SET balance = balance - ? WHERE account_number = ?", (amt, internal_acct))
                cursor.execute("UPDATE Accounts SET balance = balance + ? WHERE account_number = ?", (amt, target_acct))
                cursor.execute("""INSERT INTO Transactions (from_account, to_account, amount, tx_time, status, description)
                            VALUES (?,?,?,datetime('now'),'Successful',?)""", (internal_acct, target_acct, amt, desc))
            except Exception as ex:
                return jsonify({"success": False, "message":str(ex)}), 400
                
        elif type == "deposit": #from external account to internal account
            cursor.execute("UPDATE Accounts SET balance = balance + ? WHERE account_number = ?", (amt, internal_acct))
            cursor.execute("""INSERT INTO Transactions (from_account, to_account, amount, tx_time, status, description)
                           VALUES (NULL,?,?,datetime('now'),'Successful',?)""",
                           (internal_acct, amt, f"Deposit from {method} ending in {ext_number[-4:]}"))

        elif type == "withdraw": #from internal to external account
            source_bal = cursor.execute("SELECT balance FROM Accounts WHERE account_number = ?", (internal_acct,)).fetchone()
            if not source_bal:
                raise ValueError("Account doesn't exist")
            if source_bal["balance"] < amt:
                raise ValueError("Insufficient balance")

            cursor.execute("UPDATE Accounts SET balance = balance - ? WHERE account_number = ?", (amt, internal_acct))
            cursor.execute("""INSERT INTO Transactions (from_account, to_account, tx_time, amount, status, description)
                           VALUES (?,NULL,datetime('now'),?,'Successful',?)""",
                            (internal_acct, amt, f"Withdrawal to {method} ending in {ext_number[-4:]}"))

        else:
            raise ValueError("Invalid transaction type")

        conn.commit()
        return jsonify({"success": True, "message": "Transaction processed successfully"}), 200
    except Exception as ex:
        conn.rollback()
        return jsonify({"success": False, "message": f"Transaction failed: {str(ex)}"}), 400
    finally: #will run even if returned in try/except block
        conn.close()


