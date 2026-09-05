from database.db import (
    initialize_database,
    add_bus
)


def main():

    # Initialize tables
    initialize_database()

    print()
    print("Adding sample buses...")
    print()

    # -----------------------------------------
    # SAMPLE DATA
    # -----------------------------------------
    #
    # Replace these with your actual college
    # bus numbers and vehicle registration numbers.
    #
    # -----------------------------------------

    add_bus(
        "60",
        "MH12AB3456",
        "Bus"
    )

    add_bus(
        "61",
        "AP39AB1234",
        "Bus"
    )

    add_bus(
        "62",
        "AP39CD5678",
        "Bus"
    )

    print()
    print("Bus setup completed!")


if __name__ == "__main__":

    main()