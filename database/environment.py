import sqlite3
from datetime import datetime

from config import DATABASE_PATH


# ============================================================
# ENVIRONMENTAL DATABASE
# ============================================================

def get_connection():

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# CREATE ENVIRONMENTAL TABLE
# ============================================================

def initialize_environment_table():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS environmental_data (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            date TEXT NOT NULL,

            time TEXT NOT NULL,

            temperature REAL,

            humidity REAL,

            pm25 REAL,

            air_quality TEXT,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP

        )
        """
    )

    connection.commit()

    connection.close()

    print(
        "Environmental data table initialized successfully!"
    )


# ============================================================
# RECORD ENVIRONMENTAL DATA
# ============================================================

def record_environmental_data(
    temperature,
    humidity,
    pm25,
    air_quality
):

    connection = get_connection()

    cursor = connection.cursor()

    now = datetime.now()

    date = now.strftime(
        "%Y-%m-%d"
    )

    current_time = now.strftime(
        "%H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO environmental_data
        (
            date,
            time,
            temperature,
            humidity,
            pm25,
            air_quality
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            date,
            current_time,
            temperature,
            humidity,
            pm25,
            air_quality
        )
    )

    connection.commit()

    record_id = cursor.lastrowid

    cursor.execute(
        """
        SELECT *
        FROM environmental_data
        WHERE id = ?
        """,
        (record_id,)
    )

    row = cursor.fetchone()

    connection.close()

    return dict(row)


# ============================================================
# GET LATEST ENVIRONMENTAL DATA
# ============================================================

def get_latest_environmental_data():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM environmental_data
        ORDER BY id DESC
        LIMIT 1
        """
    )

    row = cursor.fetchone()

    connection.close()

    if row is None:

        return None

    return dict(row)


# ============================================================
# GET ENVIRONMENTAL HISTORY
# ============================================================

def get_environmental_data():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM environmental_data
        ORDER BY id DESC
        """
    )

    rows = cursor.fetchall()

    connection.close()

    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# GET DATA FOR A SPECIFIC DATE
# ============================================================

def get_environmental_data_by_date(
    selected_date
):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM environmental_data
        WHERE date = ?
        ORDER BY id DESC
        """,
        (selected_date,)
    )

    rows = cursor.fetchall()

    connection.close()

    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# GET AIR QUALITY LABEL
# ============================================================

def get_air_quality_label(pm25):

    if pm25 is None:

        return "Unknown"

    if pm25 <= 12:

        return "Good"

    elif pm25 <= 35.4:

        return "Moderate"

    elif pm25 <= 55.4:

        return "Unhealthy for Sensitive Groups"

    elif pm25 <= 150.4:

        return "Unhealthy"

    elif pm25 <= 250.4:

        return "Very Unhealthy"

    else:

        return "Hazardous"


# ============================================================
# TEST DATABASE
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("Environmental Database Test")
    print("=" * 60)

    initialize_environment_table()

    print(
        "Environmental database is ready."
    )