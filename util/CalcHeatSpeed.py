

from datetime import datetime, timedelta

from habutil.habutil.MySQLdatabase import HeatControlDataBase


def calc_heat_speed(db, room):
    cur = db.conn.cursor()
    to_date = datetime.now() - timedelta(days=40)
    from_date = to_date - timedelta(days=7)
    cur.execute('SELECT time, heattime, cyclelen, temp FROM Cycles WHERE room = %s AND time >= %s AND time <= %s ORDER BY time ASC', (room, from_date, to_date))
    rows = cur.fetchall()
    full_heating = False
    speeds = []
    for row in rows:
        time = row[0]
        heattime = row[1]
        cyclelen = row[2]
        temp = row[3]
        if full_heating:
            if heattime < cyclelen:
                full_heating = False
                duration = (time - start_time).total_seconds() / 3600
                temp_diff = temp - start_temp
                heat_speed = temp_diff / duration if duration > 0 else 0
                print(f"Full heating from {start_time} to {time} ({duration:.2f} hours), temp change: {temp_diff:.2f}°C, heat speed: {heat_speed:.4f}°C/hour")
                speeds.append(heat_speed)
        else:
            if heattime == cyclelen:
                full_heating = True
                start_time = time
                start_temp = temp

    if len(speeds) > 0:
        avg_speed = sum(speeds) / len(speeds)
        print(f"Average heat speed for room {room}: {avg_speed:.4f}°C/hour")

db = HeatControlDataBase(bForce=True)
calc_heat_speed(db, "Gerald")
calc_heat_speed(db, "Bad")
calc_heat_speed(db, "Wohnen")
calc_heat_speed(db, "Kochen")

