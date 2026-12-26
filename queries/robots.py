# BluSend
#
# Under active development NOT production ready

import sqlite3 as sq3

db = sq3.connect('database.db')
db.execute("PRAGMA foreign_keys = ON")
db.execute("""
    CREATE TABLE IF NOT EXISTS Robot (
        robot_id INTEGER PRIMARY KEY AUTOINCREMENT,
        info_time TEXT,
        connection_status TEXT NOT NULL CHECK (connection_status IN ("connected", "offboarded", "connection_dropped")),
        auth_code TEXT NOT NULL,
        robot_status TEXT CHECK (robot_status IN (NULL, "docked", "in_operation", "fulfillment", "stalled", "emergency")),
        battery INTEGER,
        runtime TEXT,
        location TEXT,
        speed TEXT,
        next_delivery_location TEXT,
    )
    """)
