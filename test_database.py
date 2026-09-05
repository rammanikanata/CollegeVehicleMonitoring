from database.db import (
    initialize_database,
    get_bus_by_vehicle_number,
    record_vehicle_in,
    record_vehicle_out,
    get_vehicle_logs,
)


def main():

    print("=" * 60)
    print("DATABASE TEST")
    print("=" * 60)

    initialize_database()

    vehicle_number = "MH12AB3456"

    print()
    print("Searching for:", vehicle_number)

    bus = get_bus_by_vehicle_number(
        vehicle_number
    )

    if not bus:

        print()
        print("BUS NOT FOUND")

        return

    print()
    print("BUS FOUND")
    print("-" * 30)

    print("Bus Number:", bus["bus_number"])
    print("Vehicle Number:", bus["vehicle_number"])
    print("Vehicle Type:", bus["vehicle_type"])

    print()
    print("Recording vehicle IN...")

    result = record_vehicle_in(
        vehicle_number
    )

    print("IN Result:", result)

    print()
    print("Recording vehicle OUT...")

    result = record_vehicle_out(
        vehicle_number
    )

    print("OUT Result:", result)

    print()
    print("=" * 60)
    print("VEHICLE LOGS")
    print("=" * 60)

    logs = get_vehicle_logs()

    for log in logs:

        print()
        print("ID:", log["id"])
        print("Bus Number:", log["bus_number"])
        print("Vehicle Number:", log["vehicle_number"])
        print("Vehicle Type:", log["vehicle_type"])
        print("Date:", log["date"])
        print("Time In:", log["time_in"])
        print("Time Out:", log["time_out"])
        print("Status:", log["status"])
        print("-" * 40)


if __name__ == "__main__":
    main()