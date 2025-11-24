import sqlite3
from flask import redirect, session, jsonify, request
from functools import wraps


def db_connection():
    conn = sqlite3.connect("astra.db")
    conn.row_factory = sqlite3.Row
    return conn

#decorator to enforce logins
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            if request.path.startswith("/api"): #API call (AJAX), so return JSON error
                return jsonify({"error": "Unauthorized", "redirect": "/login"}), 401
            #browser page load, so just redirect
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

#validates cards (for transfers). Note: as of now, doesn't accept Discover cards.
def card_check(cc): 
    if (int(cc[:2]) not in [34, 37, 51, 52, 53, 54, 55] and int(cc[0]) != 4) or (len(cc) not in [13, 15, 16]):
        return "INVALID"
    else:
        if len(cc) == 15 and (cc[:2] == "34" or cc[:2] == "37"):
            type = "AMEX"
        elif len(cc) == 16 and (int(cc[:2]) >= 51 and int(cc[:2]) <= 55):
            type = "MASTERCARD"
        elif (len(cc) == 16 or len(cc) == 13) and cc[0] == '4':
            type = "VISA"
        else:
            return "INVALID"

        sum = 0
        for i in range(len(cc)-2, -1, -2):
            digits = str(int(cc[i])*2)
            for j in range(len(digits)):
                sum += int(digits[j])
        for n in range(len(cc)-1, -1, -2):
            sum += int(cc[n])
        if sum % 10 == 0:
            return type
        else:
            return "INVALID"

def validate_password(password):
    if len(password) < 8:
        return (False, "Password must be at least 8 characters")
    elif len(password) > 20:
        return (False, "Password must be at most 20 characters")
    elif password.upper() == password:
        return (False, "Password must have at least 1 lowercase character")
    elif password.lower() == password:
        return (False, "Password must have at least 1 uppercase character")
    elif not any(char.isdigit() for char in password):
        return (False, "Password must have at least 1 number")
    elif not any(not char.isalnum() for char in password):
        return (False, "Password must have at least 1 special character")
    return (True,"")
