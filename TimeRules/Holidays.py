
import re

from datetime import datetime, timedelta
def get_all_holidays(template_tuples, start_date, end_date):
    holidays = []
    for t in template_tuples:
        formula = t[0]
        name = t[1]
        if re.match(r'^\d{2}\.\d{2}\.\d{4}$', formula):
            dt = datetime.strptime(formula, '%d.%m.%Y')
            if start_date <= dt.date() <= end_date:
                holidays.append((dt, name))
        elif re.match(r'^\d{1,2}\.\d{1,2}\.every$', formula):
            segs = formula.split('.')
            day = int(segs[0])
            month = int(segs[1])
            year = start_date.year
            dt = datetime(year, month, day)
            while dt.date() <= end_date:
                dt = datetime(year, month, day)
                if dt.date() >= start_date:
                    holidays.append((dt, name))
                year += 1
                dt = datetime(year, month, day)
        elif re.match(r'^easter[+-]\d+$', formula):
            offset = int(formula[6:])
            easter_date = calculate_easter_date(start_date.year, end_date.year)
            for ed in easter_date:
                holiday_date = ed + timedelta(days=offset)
                if start_date <= holiday_date.date() <= end_date:
                    holidays.append((holiday_date, name))
    holidays.sort(key=lambda x: x[0])  # sort by date
    return holidays

    def get_holidays_dict(self):
        cur = self.conn.cursor()
        cur.execute('SELECT date, description FROM holidays')
        holidays = {}
        for row in cur.fetchall():
            holidays[datetime.strptime(row[0], "%Y-%m-%d").date()] = row[1]
        return holidays
    
def calculate_easter_date(start_year, end_year):
    easter_dates = []
    for year in range(start_year, end_year + 1):
        a = year % 19
        b = year // 100
        c = year % 100
        d = b // 4
        e = b % 4
        f = (b + 8) // 25
        g = (b - f + 1) // 3
        h = (19 * a + b - d - g + 15) % 30
        i = c // 4
        k = c % 4
        l = (32 + 2 * e + 2 * i - h - k) % 7
        m = (a + 11 * h + 22 * l) // 451
        month = (h + l - 7 * m + 114) // 31
        day = ((h + l - 7 * m + 114) % 31) + 1
        easter_dates.append(datetime(year, month, day))
    return easter_dates

