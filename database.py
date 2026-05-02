import sqlite3
from datetime import datetime, timedelta

# Set to 1 if your Windows clock is on CET (winter time) instead of CEST (summer time).
# Set to 0 once Windows automatically corrects to CEST.
# On Railway (UTC server), set to 0.
UTC_OFFSET_HOURS = 0

def _current_utc():
    return datetime.utcnow() - timedelta(hours=UTC_OFFSET_HOURS)

def _time_string(dt):
    if int(dt.strftime("%M")) >= 30:
        return f"{dt.strftime('%H')}:30"
    return f"{dt.strftime('%H')}:00"

def getPrice():
    conn = sqlite3.connect('prices.db')
    c = conn.cursor()

    current_datetime = _current_utc()
    time_string = _time_string(current_datetime)
    current_table = int(current_datetime.strftime('%d'))
    table_name = f"Day{current_table}"

    c.execute(f"SELECT * FROM {table_name} WHERE TimeUTC >= '{time_string}' ORDER BY TimeUTC LIMIT 48")
    data = list(c.fetchall())

    if len(data) < 48:
        next_table = current_table + 1
        if next_table <= 31:
            c.execute(f"SELECT * FROM Day{next_table} ORDER BY TimeUTC LIMIT {48 - len(data)}")
            data.extend(c.fetchall())

    conn.close()
    return data


def getDailyPrice():
    conn = sqlite3.connect('prices.db')
    c = conn.cursor()

    current_day = int(_current_utc().strftime('%d'))
    table_name = f"Day{current_day}"

    c.execute(f"SELECT * FROM {table_name} WHERE TimeUTC >= '00:00' AND (FuelPrice <= 750 OR CO2Price <= 130)")
    data = c.fetchall()

    conn.close()
    return data, current_day


def getCurrentPrice():
    conn = sqlite3.connect("prices.db")
    c = conn.cursor()

    current_datetime = _current_utc()
    time_string = _time_string(current_datetime)
    table_name = f"Day{int(current_datetime.strftime('%d'))}"

    c.execute(f"SELECT * FROM {table_name} WHERE TimeUTC == '{time_string}'")
    data = c.fetchone()

    conn.close()
    return data, table_name


def updateFuel(table_name, time, fuel):
    conn = sqlite3.connect("prices.db")
    c = conn.cursor()
    c.execute(f"SELECT * FROM {table_name} WHERE TimeUTC == '{time}'")
    data = c.fetchone()
    c.execute(f"UPDATE {table_name} SET FuelPrice={fuel} WHERE TimeUTC == '{time}'")
    conn.commit()
    conn.close()
    return f"Successfully Updated fuel of {time} of {table_name} from {data[1]} to {fuel}"


def updateCO2(table_name, time, co2):
    conn = sqlite3.connect("prices.db")
    c = conn.cursor()
    c.execute(f"SELECT * FROM {table_name} WHERE TimeUTC == '{time}'")
    data = c.fetchone()
    c.execute(f"UPDATE {table_name} SET CO2Price={co2} WHERE TimeUTC == '{time}'")
    conn.commit()
    conn.close()
    return f"Successfully Updated CO2 of {time} of {table_name} from {data[2]} to {co2}"


def updateBoth(table_name, time, fuel, co2):
    conn = sqlite3.connect("prices.db")
    c = conn.cursor()
    c.execute(f"SELECT * FROM {table_name} WHERE TimeUTC == '{time}'")
    data = c.fetchone()
    c.execute(f"UPDATE {table_name} SET FuelPrice={fuel}, CO2Price={co2} WHERE TimeUTC == '{time}'")
    conn.commit()
    conn.close()
    return f"Successfully Updated Fuel and CO2 of {time} of {table_name} from {data[1]}, {data[2]} to {fuel}, {co2}"
