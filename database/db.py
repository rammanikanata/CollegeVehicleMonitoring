import sqlite3
import os
from datetime import datetime
from difflib import SequenceMatcher


# -----------------------------------------
# Database location
# -----------------------------------------
DATABASE_PATH = "database/vehicle_data.db"


# -----------------------------------------
# Get database connection
# -----------------------------------------
def get_connection():
    """
    Create and return a SQLite database connection.
    """

    os.makedirs(
        os.path.dirname(DATABASE_PATH),
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


# -----------------------------------------
# Initialize database
# -----------------------------------------
def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    # -------------------------------------
    # Bus Master Table
    # -------------------------------------
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS buses (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            bus_number TEXT NOT NULL UNIQUE,

            vehicle_number TEXT NOT NULL UNIQUE,

            vehicle_type TEXT DEFAULT 'Bus',

            active INTEGER DEFAULT 1,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # -------------------------------------
    # Vehicle Logs Table
    # -------------------------------------
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS vehicle_logs (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            bus_number TEXT,

            vehicle_number TEXT NOT NULL,

            vehicle_type TEXT DEFAULT 'Bus',

            date TEXT NOT NULL,

            time_in TEXT,

            time_out TEXT,

            status TEXT NOT NULL,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.commit()

    connection.close()

    print("Database initialized successfully!")


# -----------------------------------------
# Add Bus
# -----------------------------------------
def add_bus(
    bus_number,
    vehicle_number,
    vehicle_type="Bus"
):

    connection = get_connection()

    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            INSERT INTO buses
            (
                bus_number,
                vehicle_number,
                vehicle_type
            )
            VALUES (?, ?, ?)
            """,
            (
                str(bus_number),
                vehicle_number.upper(),
                vehicle_type
            )
        )

        connection.commit()

        print(
            f"Bus added: "
            f"{bus_number} -> {vehicle_number.upper()}"
        )

        return True

    except sqlite3.IntegrityError:

        print(
            f"Bus already exists: "
            f"{vehicle_number.upper()}"
        )

        return False

    finally:

        connection.close()


# -----------------------------------------
# Find Bus by Vehicle Number
# -----------------------------------------
def get_bus_by_vehicle_number(
    vehicle_number
):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM buses
        WHERE vehicle_number = ?
        AND active = 1
        """,
        (
            vehicle_number.upper(),
        )
    )

    bus = cursor.fetchone()

    connection.close()

    return bus


# -----------------------------------------
# Get all buses
# -----------------------------------------
def get_all_buses():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM buses
        WHERE active = 1
        ORDER BY bus_number
        """
    )

    buses = cursor.fetchall()

    connection.close()

    return buses


# -----------------------------------------
# Record Vehicle IN
# -----------------------------------------
def record_vehicle_in(
    vehicle_number,
    vehicle_type="Bus"
):

    vehicle_number = vehicle_number.upper()

    now = datetime.now()

    date = now.strftime(
        "%Y-%m-%d"
    )

    time_in = now.strftime(
        "%H:%M:%S"
    )

    # Find bus information
    bus = get_bus_by_vehicle_number(
        vehicle_number
    )

    if bus:

        bus_number = bus["bus_number"]

        vehicle_type = bus["vehicle_type"]

    else:

        bus_number = None

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO vehicle_logs
        (
            bus_number,
            vehicle_number,
            vehicle_type,
            date,
            time_in,
            time_out,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            bus_number,
            vehicle_number,
            vehicle_type,
            date,
            time_in,
            None,
            "IN"
        )
    )

    connection.commit()

    connection.close()

    return {
        "bus_number": bus_number,
        "vehicle_number": vehicle_number,
        "vehicle_type": vehicle_type,
        "date": date,
        "time_in": time_in,
        "status": "IN"
    }


# -----------------------------------------
# Record Vehicle OUT
# -----------------------------------------
def record_vehicle_out(
    vehicle_number
):

    vehicle_number = vehicle_number.upper()

    now = datetime.now()

    time_out = now.strftime(
        "%H:%M:%S"
    )

    connection = get_connection()

    cursor = connection.cursor()

    # Find the latest open IN record
    cursor.execute(
        """
        SELECT id
        FROM vehicle_logs
        WHERE vehicle_number = ?
        AND status = 'IN'
        AND time_out IS NULL
        ORDER BY id DESC
        LIMIT 1
        """,
        (
            vehicle_number,
        )
    )

    log = cursor.fetchone()

    if log is None:

        connection.close()

        return None

    cursor.execute(
        """
        UPDATE vehicle_logs

        SET
            time_out = ?,
            status = 'OUT'

        WHERE id = ?
        """,
        (
            time_out,
            log["id"]
        )
    )

    connection.commit()

    connection.close()

    return {
        "vehicle_number": vehicle_number,
        "time_out": time_out,
        "status": "OUT"
    }


# -----------------------------------------
# Check whether vehicle has open IN record
# -----------------------------------------
def get_open_vehicle_log(
    vehicle_number
):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM vehicle_logs

        WHERE vehicle_number = ?
        AND status = 'IN'
        AND time_out IS NULL

        ORDER BY id DESC
        LIMIT 1
        """,
        (
            vehicle_number.upper(),
        )
    )

    log = cursor.fetchone()

    connection.close()

    return log


# -----------------------------------------
# Get vehicle history
# -----------------------------------------
def get_vehicle_logs():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM vehicle_logs
        ORDER BY id DESC
        """
    )

    logs = cursor.fetchall()

    connection.close()

    return logs
# -----------------------------------------
# Normalize vehicle number
# -----------------------------------------
def normalize_vehicle_number(vehicle_number):

    if not vehicle_number:
        return ""

    return "".join(
        char
        for char in vehicle_number.upper()
        if char.isalnum()
    )


# -----------------------------------------
# Find closest registered vehicle
# -----------------------------------------
def find_closest_bus(
    vehicle_number,
    minimum_similarity=0.72
):
    """
    Compare an OCR result against all
    registered vehicles.

    Returns the closest registered bus
    if similarity is high enough.
    """

    vehicle_number = normalize_vehicle_number(
        vehicle_number
    )

    if not vehicle_number:
        return None

    buses = get_all_buses()

    if not buses:
        return None

    best_bus = None
    best_score = 0.0

    for bus in buses:

        registered_number = normalize_vehicle_number(
            bus["vehicle_number"]
        )

        score = SequenceMatcher(
            None,
            vehicle_number,
            registered_number
        ).ratio()

        if score > best_score:

            best_score = score

            best_bus = bus

    if (
        best_bus is not None
        and best_score >= minimum_similarity
    ):

        return {
            "bus": best_bus,
            "score": best_score
        }

    return None