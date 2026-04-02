
import yaml

class Params:
    sday = {'Montag': 'Mon', 'Dienstag': 'Tue', 'Mittwoch': 'Wed', 'Donnerstag': 'Thu',
            'Freitag': 'Fri', 'Samstag': 'Sat', 'Sonntag': 'Sun'}
    def __init__(self, path):
        self.path = path
        with open(path, 'r') as f:
            self.data = yaml.safe_load(f)  # Use safe_load instead of load

    def get(self, room, day, key, hard=False, default=None):
        room = 'ROM_' + room
        day = 'DAY_' + self.sday.get(day, day) if day is not None else None

        if room in self.data:
            room_data = self.data[room]
            if day is not None:
                if day in room_data:
                    day_data = room_data[day]
                    if key in day_data:
                        return day_data.get(key, default)
                if hard:
                    return None
            return room_data.get(key, default)
        return None

    def set(self, room, day, key, value):
        room = 'ROM_' + room
        day = 'DAY_' + self.sday.get(day, day) if day is not None else None
        if room not in self.data:
            self.data[room] = {}
        if day is not None and day not in self.data[room] and value is not None:
            self.data[room][day] = {}
        if day is None:
            self.data[room][key] = value
        else:
            self.data[room][day][key] = value

    def delete_key(self, room, day, key):
        room = 'ROM_' + room
        day = 'DAY_' + self.sday.get(day, day) if day is not None else None

        if day is None:
            del self.data[room][key]
        else:
            if day in self.data[room] and key in self.data[room][day]:
                del self.data[room][day][key]
                if len(self.data[room][day]) == 0:
                    del self.data[room][day]

    def save(self):
        with open(self.path, 'w') as f:
            yaml.dump(self.data, f)