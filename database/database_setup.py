import sqlite3

DATABASE = "database/vehicle_data.db"


def create_database():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # -------------------------------
    # Bus Master Table
    # -------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS buses(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        bus_number INTEGER NOT NULL,

        vehicle_number TEXT UNIQUE NOT NULL,

        vehicle_type TEXT NOT NULL

    )
    """)

    # -------------------------------
    # Vehicle Logs
    # -------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vehicle_logs(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        bus_number INTEGER,

        vehicle_number TEXT,

        vehicle_type TEXT,

        date TEXT,

        time_in TEXT,

        time_out TEXT,

        status TEXT

    )
    """)

    conn.commit()
    conn.close()

    print("Database Created Successfully!")


if __name__ == "__main__":
    create_database()