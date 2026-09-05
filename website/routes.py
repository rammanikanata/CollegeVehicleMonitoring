from flask import Blueprint, render_template, request, Response, jsonify
import time

from database.db import get_all_buses, get_vehicle_logs

from database.environment import (
    initialize_environment_table,
    get_latest_environmental_data,
    get_environmental_data,
    get_environmental_data_by_date
)

from live_monitor import LiveMonitor


bp = Blueprint("website", __name__)

live_monitor = None


# ============================================================
# LIVE MONITOR
# ============================================================

def get_live_monitor():

    global live_monitor

    if live_monitor is None:

        print("=" * 60)
        print("Starting Live Monitoring...")
        print("=" * 60)

        live_monitor = LiveMonitor()

    return live_monitor


# ============================================================
# DASHBOARD
# ============================================================

@bp.route("/")
def index():

    buses = get_all_buses()
    logs = get_vehicle_logs()

    total_buses = len(buses)

    vehicles_in = 0
    vehicles_out = 0

    for log in logs:

        status = str(log["status"]).upper()

        if status == "IN":
            vehicles_in += 1

        elif status == "OUT":
            vehicles_out += 1

    return render_template(
        "index.html",
        buses=buses,
        logs=logs,
        total_buses=total_buses,
        vehicles_in=vehicles_in,
        vehicles_out=vehicles_out
    )


# ============================================================
# REGISTERED VEHICLES
# ============================================================

@bp.route("/vehicles")
def vehicles():

    buses = get_all_buses()

    return render_template(
        "registered_vehicles.html",
        buses=buses
    )


# ============================================================
# VEHICLE IN / OUT LOG
# ============================================================

@bp.route("/vehicle-log")
def vehicle_log():

    all_logs = get_vehicle_logs()

    selected_date = request.args.get(
        "date",
        ""
    ).strip()

    if selected_date:

        logs = []

        for log in all_logs:

            log_date = str(
                log["date"]
            ).strip()

            if log_date == selected_date:
                logs.append(log)

    else:

        logs = all_logs

    total_records = len(logs)

    vehicles_in = 0
    vehicles_out = 0

    for log in logs:

        status = str(
            log["status"]
        ).upper().strip()

        if status == "IN":
            vehicles_in += 1

        elif status == "OUT":
            vehicles_out += 1

    return render_template(
        "vehicle_log.html",
        logs=logs,
        selected_date=selected_date,
        total_records=total_records,
        vehicles_in=vehicles_in,
        vehicles_out=vehicles_out
    )


# ============================================================
# VEHICLE HISTORY
# ============================================================

@bp.route("/history")
def history():

    logs = get_vehicle_logs()

    return render_template(
        "history.html",
        logs=logs
    )


# ============================================================
# LIVE MONITORING
# ============================================================

@bp.route("/live")
def live():

    monitor = get_live_monitor()

    return render_template(
        "live_monitor.html",
        status=monitor.get_status()
    )


# ============================================================
# CAMERA STREAM
# ============================================================

def generate_camera_stream():

    monitor = get_live_monitor()

    while True:

        frame = monitor.get_jpeg_frame()

        if frame is None:

            time.sleep(0.1)

            continue

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + frame
            + b"\r\n"
        )


@bp.route("/video-feed")
def video_feed():

    return Response(
        generate_camera_stream(),
        mimetype=(
            "multipart/x-mixed-replace; "
            "boundary=frame"
        )
    )


# ============================================================
# LIVE STATUS
# ============================================================

@bp.route("/live-status")
def live_status():

    monitor = get_live_monitor()

    return jsonify(
        monitor.get_status()
    )


# ============================================================
# ENVIRONMENTAL DATA
# ============================================================

@bp.route("/environment")
def environment():

    initialize_environment_table()

    latest = get_latest_environmental_data()

    data = get_environmental_data()

    return render_template(
        "environment.html",
        latest=latest,
        data=data
    )


# ============================================================
# REPORTS
# ============================================================

@bp.route("/reports")
def reports():

    # --------------------------------------------------------
    # SELECTED DATE
    # --------------------------------------------------------

    selected_date = request.args.get(
        "date",
        ""
    ).strip()


    # --------------------------------------------------------
    # VEHICLE DATA
    # --------------------------------------------------------

    buses = get_all_buses()

    all_logs = get_vehicle_logs()


    if selected_date:

        logs = []

        for log in all_logs:

            log_date = str(
                log["date"]
            ).strip()

            if log_date == selected_date:

                logs.append(log)

    else:

        logs = all_logs


    total_buses = len(buses)

    vehicles_in = 0

    vehicles_out = 0


    for log in logs:

        status = str(
            log["status"]
        ).upper().strip()


        if status == "IN":

            vehicles_in += 1


        elif status == "OUT":

            vehicles_out += 1


    total_records = len(logs)


    # --------------------------------------------------------
    # ENVIRONMENTAL DATA
    # --------------------------------------------------------

    initialize_environment_table()


    if selected_date:

        environmental_data = (
            get_environmental_data_by_date(
                selected_date
            )
        )

    else:

        environmental_data = (
            get_environmental_data()
        )


    average_temperature = None

    average_humidity = None

    average_pm25 = None


    if environmental_data:

        temperature_values = []

        humidity_values = []

        pm25_values = []


        for row in environmental_data:

            if row["temperature"] is not None:

                temperature_values.append(
                    float(row["temperature"])
                )


            if row["humidity"] is not None:

                humidity_values.append(
                    float(row["humidity"])
                )


            if row["pm25"] is not None:

                pm25_values.append(
                    float(row["pm25"])
                )


        if temperature_values:

            average_temperature = round(
                sum(temperature_values)
                / len(temperature_values),
                2
            )


        if humidity_values:

            average_humidity = round(
                sum(humidity_values)
                / len(humidity_values),
                2
            )


        if pm25_values:

            average_pm25 = round(
                sum(pm25_values)
                / len(pm25_values),
                2
            )


    # --------------------------------------------------------
    # REPORT PAGE
    # --------------------------------------------------------

    return render_template(
        "reports.html",

        total_buses=total_buses,

        vehicles_in=vehicles_in,

        vehicles_out=vehicles_out,

        total_records=total_records,

        logs=logs,

        average_temperature=average_temperature,

        average_humidity=average_humidity,

        average_pm25=average_pm25,

        selected_date=selected_date
    )
  # ============================================================
# SETTINGS
# ============================================================

@bp.route("/settings")
def settings():

    return render_template(
        "settings.html"
    )