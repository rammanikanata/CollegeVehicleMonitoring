from database.db import (
    initialize_database,
    find_closest_bus,
)


def test_plate(plate):

    print()
    print("=" * 60)
    print("Testing OCR:", plate)

    result = find_closest_bus(
        plate,
        minimum_similarity=0.72
    )

    if result:

        bus = result["bus"]
        score = result["score"]

        print(
            "MATCH FOUND"
        )

        print(
            "OCR:",
            plate
        )

        print(
            "Registered:",
            bus["vehicle_number"]
        )

        print(
            "Bus Number:",
            bus["bus_number"]
        )

        print(
            "Similarity:",
            f"{score:.2f}"
        )

    else:

        print(
            "NO MATCH"
        )


def main():

    initialize_database()

    # Correct OCR
    test_plate(
        "MH12AB3456"
    )

    # Typical OCR mistakes
    test_plate(
        "MH72AD3456"
    )

    test_plate(
        "MA12AB3456"
    )

    # Incomplete OCR
    test_plate(
        "3456"
    )

    # Completely different vehicle
    test_plate(
        "KA01XY9999"
    )


if __name__ == "__main__":

    main()