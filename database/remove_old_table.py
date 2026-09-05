import sqlite3

conn = sqlite3.connect("database/vehicle_data.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS vehicles")

conn.commit()
conn.close()

print("Old 'vehicles' table removed successfully!")