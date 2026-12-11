# BluSend
#
# Fully compliant with component specific requirements
# Basic functionality tests passed

import sqlite3 as sq3
import bcrypt
from queries import logs

db = sq3.connect("database.db")
db.execute("PRAGMA foreign_keys = ON")
cur = db.cursor()
cur.execute('''CREATE TABLE IF NOT EXISTS Parcel (
    user_id INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('Added', 'Delivery Due', 'Collection Due', 'Priority (Delivery)', 'Priority (Collection)', 'Delivered', 'Collected', 'Delivery Failed', 'Collection Failed')),
    tracking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nAttempt POSITIVE_INTEGER NOT NULL,
    otp TEXT,
    compartment_number INTEGER NOT NULL CHECK (compartment_number >= 0),
    FOREIGN KEY (user_id) REFERENCES User(user_id)
            ON DELETE CASCADE
            ON UPDATE CASCADE
)''')


def add_parcel(user_id):
    add_cur = db.cursor()
    add_cur.execute("INSERT INTO Parcel VALUES (?, 'Added', NULL, 0, NULL, 0)", (user_id,))
    tracking_id = add_cur.lastrowid
    db.commit()
    logs.create_log(tracking_id, "Add Parcel", f"Parcel added. Attributed to user {user_id}")
    return "Parcel Added"

def set_otp(tracking_id, hashed_otp):
    otp_cur = db.cursor()
    otp_cur.execute("UPDATE Parcel SET otp = ? WHERE tracking_id = ?", (hashed_otp, tracking_id))
    db.commit()
    logs.create_log(tracking_id, "OTP Creation", "OTP Created.")
    return "OTP Set"

def verify_otp(tracking_id, entered_otp):
    ver_cur = db.cursor()
    ver_cur.execute("SELECT otp FROM Parcel WHERE tracking_id = ?", (tracking_id,))
    row = ver_cur.fetchone()
    if row is None or row[0] is None:
        return False
    verification_result = bcrypt.checkpw(bytes(entered_otp.encode('utf-8')), row[0].encode('utf-8'))
    if verification_result:
        logs.create_log(tracking_id, "OTP Verification", "Successful OTP Verification")
    else:
        logs.create_log(tracking_id, "OTP Verification", "Unsuccessful OTP Verification")
    return verification_result

def change_owner(tracking_id, new_user_id):
    chg_usr_cur = db.cursor()
    chg_usr_cur.execute('''
        UPDATE Parcel
        SET user_id = ?
        WHERE tracking_id = ?
        ''', (new_user_id, tracking_id))
    db.commit()
    logs.create_log(tracking_id, "Owner Change", f"Attributed User changed to User {new_user_id}")

    return f"Owner Changed, new user_id = {new_user_id}"

def change_status(tracking_id, new_status):
    chg_sta_cur = db.cursor()
    chg_sta_cur.execute('''
        UPDATE Parcel
        SET status = ?
        WHERE tracking_id = ?
        ''', (new_status, tracking_id))
    db.commit()
    logs.create_log(tracking_id, "Status Change", f"Parcel status changed to {new_status}")
    return f"Status Changed to {new_status}"

def remove_parcel(tracking_id):
    del_cur = db.cursor()
    del_cur.execute('DELETE FROM Parcel WHERE tracking_id = ?', (tracking_id,))
    db.commit()
    return f"Deleted Parcel {tracking_id}"

def increment_attempt(tracking_id):
    inc_cur = db.cursor()
    inc_cur.execute('SELECT nAttempt FROM Parcel WHERE tracking_id = ?', (tracking_id,))
    current_count = inc_cur.fetchall()
    inc_cur.execute('''
        UPDATE Parcel
        SET nAttempt = ?
        WHERE tracking_id = ?
        ''', (current_count[0][0] + 1, tracking_id))
    db.commit()
    return f'Count incremented. Current count = {current_count[0][0] + 1}'

def decrement_attempt(tracking_id):
    inc_cur = db.cursor()
    inc_cur.execute('SELECT nAttempt FROM Parcel WHERE tracking_id = ?', (tracking_id,))
    current_count = inc_cur.fetchall()
    inc_cur.execute('''
        UPDATE Parcel
        SET nAttempt = ?
        WHERE tracking_id = ?
        ''', (current_count[0][0] - 1, tracking_id))
    db.commit()
    return f'Count incremented. Current count = {current_count[0][0] - 1}'

def all_parcels(user_id = None):
    all_cur = db.cursor()
    all_cur.execute(f'SELECT user_id, status, tracking_id, nAttempt, compartment_number FROM Parcel {"WHERE user_id = ?" if user_id  else " "} ', (user_id,) if user_id else ())
    result = all_cur.fetchall()
    return result

def parcels_by_status(status):
    pbs_cur = db.cursor()
    pbs_cur.execute('SELECT user_id, status, tracking_id, nAttempt, otp, compartment_number FROM Parcel WHERE status = ?', (status,))
    return pbs_cur.fetchall()

def parcels_by_id(id):
    pbi_cur = db.cursor()
    pbi_cur.execute('SELECT user_id, status, tracking_id, nAttempt, otp, compartment_number FROM Parcel WHERE tracking_id = ?', (id,))
    return pbi_cur.fetchall()

def assign_compartment(tracking_id, compartment_number):
    ac_cur = db.cursor()
    ac_cur.execute('''
        UPDATE Parcel
        SET compartment_number = ?
        WHERE tracking_id = ?
        ''', (compartment_number, tracking_id))
    db.commit()
    return f'Compartment number updated to {compartment_number}'

def parcel_by_compartment(compartment_number):
    pbc_cur = db.cursor()
    pbc_cur.execute(' SELECT user_id, status, tracking_id, nAttempt, otp, compartment_number FROM Parcel WHERE compartment_number = ?', (compartment_number,))
    return pbc_cur.fetchall()
