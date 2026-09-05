import time
import random

from database.environment import (
    initialize_environment_table,
    record_environmental_data,
    get_air_quality_label
)


# ============================================================
# ENVIRONMENT MONITORING SETTINGS
# ============================================================

READ_INTERVAL = 10


# ============================================================
# SIMULATED SENSOR READING
# ============================================================

def read_environment():

    # Simulated temperature
    temperature = round(
        random.uniform(28.0, 34.0),
        1
    )

    # Simulated humidity
    humidity = round(
        random.uniform(50.0, 75.0),
        1
    )

    # Simulated PM2.5
    pm25 = round(
        random.uniform(8.0, 45.0),
        1
    )

    return temperature, humidity, pm25


# ============================================================
# MAIN MONITOR
# ============================================================

def main():

    print("=" * 60)
    print("COLLEGE ENVIRONMENTAL MONITORING SYSTEM")
    print("=" * 60)

    print()
    print("Initializing environmental database...")

    initialize_environment_table()

    print()
    print("Environmental monitoring started.")
    print(f"Reading interval: {READ_INTERVAL} seconds")
    print()
    print("Press CTRL+C to stop.")
    print()

    try:

        while True:

            # Read environmental values
            temperature, humidity, pm25 = read_environment()

            # Determine air quality
            air_quality = get_air_quality_label(pm25)

            # Store in database
            data = record_environmental_data(
                temperature,
                humidity,
                pm25,
                air_quality
            )

            print(
                f"[{data['date']} {data['time']}] "
                f"Temperature: {temperature} °C | "
                f"Humidity: {humidity} % | "
                f"PM2.5: {pm25} µg/m³ | "
                f"Air Quality: {air_quality}"
            )

            # Wait before next reading
            time.sleep(READ_INTERVAL)

    except KeyboardInterrupt:

        print()
        print("=" * 60)
        print("Environmental monitoring stopped.")
        print("=" * 60)


if __name__ == "__main__":
    main()