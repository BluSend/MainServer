# BluSend
#
# Under active Development NOT production ready


import sqlite3 as sq3


db = sq3.connect('database.db')
db.execute("PRAGMA foreign_keys = ON")
db.execute("""
    CREATE TABLE IF NOT EXISTS Log (
        tracking_id INTEGER NOT NULL,
        type TEXT NOT NULL CHECK (type IN ('Add Parcel', 'OTP Creation', 'OTP Verification', 'Owner Change', 'Status Change', 'Remove Parcel', 'nAttempt Change', 'Assign Compartment')),
        message TEXT NOT NULL,
        FOREIGN KEY (tracking_id) REFERENCES Parcel(tracking_id)
                ON DELETE CASCADE
                ON UPDATE CASCADE
    )
    """)


def create_log(tracking_id, type, message):
    log_cur = db.cursor()
    log_cur.execute('INSERT INTO Log VALUES (?, ?, ?)', (tracking_id, type, message))
    db.commit()
    return "Logged"
