from database.environment import (
    initialize_environment_table,
    record_environmental_data,
    get_air_quality_label
)


def main():

    print("=" * 60)
    print("ENVIRONMENTAL DATA TEST")
    print("=" * 60)

    # Make sure the table exists
    initialize_environment_table()

    # --------------------------------------------------------
    # Test Reading 1
    # --------------------------------------------------------

    temperature = 31.5
    humidity = 64.0
    pm25 = 18.5

    air_quality = get_air_quality_label(pm25)

    data = record_environmental_data(
        temperature,
        humidity,
        pm25,
        air_quality
    )

    print()
    print("Environmental reading recorded successfully!")
    print()
    print(f"Temperature : {data['temperature']} °C")
    print(f"Humidity    : {data['humidity']} %")
    print(f"PM2.5       : {data['pm25']} µg/m³")
    print(f"Air Quality : {data['air_quality']}")
    print(f"Date        : {data['date']}")
    print(f"Time        : {data['time']}")
    print(f"Record ID   : {data['id']}")

    print()
    print("=" * 60)
    print("TEST COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()