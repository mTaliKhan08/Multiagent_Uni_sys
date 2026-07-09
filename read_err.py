import sqlite3
import json

conn = sqlite3.connect('data/logs/audit.db')
cur = conn.cursor()
cur.execute("SELECT event_data FROM audit_events WHERE event_type='EXECUTION_ERROR' ORDER BY timestamp DESC LIMIT 5")
rows = cur.fetchall()
for r in rows:
    print(r[0])
