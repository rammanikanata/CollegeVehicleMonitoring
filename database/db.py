import sqlite3
from config import DATABASE_PATH


def get_connection():
    """
    Create and return a database connection.
    """
    return sqlite3.connect(DATABASE_PATH)


def create_tables():
    """
    Create the vehicles table if it doesn't exist.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT NOT NULL,
            vehicle_type TEXT,
            date TEXT,
            time TEXT,
            camera TEXT,
            status TEXT
        )
    """)

    connection.commit()
    connection.close()


def insert_vehicle(vehicle_number, vehicle_type, date, time, camera, status):
    """
    Insert a new vehicle record.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO vehicles
        (vehicle_number, vehicle_type, date, time, camera, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        vehicle_number,
        vehicle_type,
        date,
        time,
        camera,
        status
    ))

    connection.commit()
    connection.close()


def vehicle_exists(vehicle_number):
    """
    Check whether a vehicle number already exists.
    Returns True if found, otherwise False.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM vehicles
        WHERE vehicle_number = ?
    """, (vehicle_number,))

    vehicle = cursor.fetchone()

    connection.close()

    return vehicle is not None


def get_all_vehicles():
    """
    Return all vehicle records.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM vehicles
        ORDER BY id DESC
    """)

    vehicles = cursor.fetchall()

    connection.close()

    return vehicles


def search_vehicle(vehicle_number):
    """
    Search a vehicle by number.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM vehicles
        WHERE vehicle_number = ?
    """, (vehicle_number,))

    vehicle = cursor.fetchone()

    connection.close()

    return vehicle


def delete_vehicle(vehicle_number):
    """
    Delete a vehicle record.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM vehicles
        WHERE vehicle_number = ?
    """, (vehicle_number,))

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_tables()
    print("Database initialized successfully.")