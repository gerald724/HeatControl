from datetime import datetime, timezone, time, date
from zoneinfo import ZoneInfo

# At the top of your code or in a utils module
BERLIN_TZ = ZoneInfo('Europe/Berlin')

def now_berlin():
    return datetime.now(BERLIN_TZ)

def datetime_berlin(*args, **kwargs):
    """Create timezone-aware datetime in Berlin timezone"""
    return datetime(*args, **kwargs, tzinfo=BERLIN_TZ)

def strptime_berlin(date_string, format):
    """Parse a datetime string into a timezone-aware datetime in Berlin timezone"""
    dt_naive = datetime.strptime(date_string, format)
    return dt_naive.replace(tzinfo=BERLIN_TZ)

def berlin_start_of_day(dt):
    if isinstance(dt, date):
        return datetime.combine(dt, time(0, 0)).astimezone(BERLIN_TZ)
    """Return the start of the day (00:00) for the given datetime in Berlin timezone"""
    return dt.astimezone(BERLIN_TZ).replace(hour=0, minute=0, second=0, microsecond=0)

def berlin_at(dt, hour, minute=0, second=0):
    """Return a datetime at the specified hour, minute, second in Berlin timezone on the same date as dt"""
    if isinstance(dt, date):
        dt =  datetime.combine(dt, time(0, 0)).astimezone(BERLIN_TZ)
    else:
        dt = dt.astimezone(BERLIN_TZ)
    if isinstance(hour, time):
        hour, minute, second = hour.hour, hour.minute, hour.second
    return dt.replace(hour=hour, minute=minute, second=second, microsecond=0)

def timestampFromDB(ts):
    if ts is None:
        return None
    if isinstance(ts, datetime):
        return ts.astimezone(BERLIN_TZ)
    if '+' in ts or '-' in ts[10:]:
        return datetime.fromisoformat(ts).astimezone(BERLIN_TZ)
    if len(ts) == 10:
        fmt = "%Y-%m-%d"
    else:
        fmt = "%Y-%m-%dT%H:%M:%S" if 'T' in ts else "%Y-%m-%d %H:%M:%S"
    return datetime.strptime(ts, fmt).replace(tzinfo=BERLIN_TZ)
    return None if ts is None else datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").replace(tzinfo=BERLIN_TZ)


#dt = timestampFromDB("2024-06-10 15:30:00")
#print(dt)