from datetime import datetime, timedelta
from TimeRules.Database import get_database

from TimeRules.BerlinTimeZone import timestampFromDB

class TimeRule:
    def __init__(self):
        self.id = None
        self.target = None
        self.start = None
        self.end = None
        self.repeat_days = None
        self.valid_to = None
        self.comment = None
        self.priority = 3

    def clear(self):
        self.__init__()

    def valid(self):
        return self.id is not None and self.id > 0

    def create_table(self):
        db = get_database()
        cur = db.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS time_rules (
                id INTEGER AUTO_INCREMENT PRIMARY KEY,
                target TEXT NOT NULL,
                start DATETIME NOT NULL,
                end DATETIME NOT NULL,
                repeat_days INT,
                valid_to DATETIME,
                comment TEXT NOT NULL,
                priority INTEGER NOT NULL,
            """
            + self.get_db_column_definition() +
            """
                last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    def load_from_db(self, id):
        db = get_database()
        cur = db.conn.cursor()
        comma = ', ' if self.get_db_column_names() != '' else ''
        cmd = 'SELECT id, target, start, end, repeat_days, valid_to, comment, priority' + comma + self.get_db_column_names() +  ' FROM time_rules WHERE id = %s'
        cur.execute(cmd,  (id,))
        row = cur.fetchone()
        if row:
            self.from_row(row)

    def from_row(self, row):
        self.id = row[0]
        self.target = row[1]
        self.start = timestampFromDB(row[2])
        self.end = timestampFromDB(row[3])
        self.repeat_days = row[4]
        self.valid_to = timestampFromDB(row[5])
        self.comment = row[6]
        self.priority = row[7]
        self.from_row_additional(row[8:])

    def to_db_row(self):
        ret = (
            self.target,
            self.start,
            self.end,
            self.repeat_days,
            self.valid_to,
            self.comment,
            self.priority
        ) + self.to_db_row_additional()
        return ret 
    
    def update_in_db(self):
        db = get_database()
        cur = db.conn.cursor()
        if self.id is None:
            comma = ', ' if self.get_db_column_names() != '' else ''
            cmd =  'INSERT INTO time_rules (target, start, end, repeat_days, valid_to, comment, priority' + comma + self.get_db_column_names() + ') VALUES (%s, %s, %s, %s, %s, %s, %s'  + comma + self.get_db_column_placeholders() + ')'
            values = self.to_db_row()
            cur.execute(cmd, values)
            self.id = cur.lastrowid
        else:
            extra_columns = ''
            if self.get_db_column_names() != '':
                extra_columns = ', ' + self.get_db_column_names() + ' = ' + self.get_db_column_placeholders()
            cmd = 'UPDATE time_rules SET target = %s, start = %s, end = %s, repeat_days = %s, valid_to = %s, comment = %s, priority = %s' + extra_columns + ' WHERE id = %s'
            cur.execute(cmd, self.to_db_row() + (self.id,))
        db.conn.commit()

    def delete_from_db(self):
        db = get_database()
        if self.id is not None:
            cur = db.conn.cursor()
            cmd = 'DELETE FROM time_rules WHERE id = %s'
            cur.execute(cmd, (self.id,))
            db.conn.commit()    
            self.id = None

    @staticmethod
    def get_db_column_names():
        return ""
    
    @staticmethod
    def get_db_column_placeholders():
        return ""
    
    def from_row_additional(self, additional_data):
        pass

    def to_db_row_additional(self):
        return ()
    
    def display_text(self):
        return 'BaseRule'
    
    def draw(self, canvas):
        color = self.get_color()
        iter_start = self.start         # todo: Startpunkt berechnen und nicht über Iteration erreichen
        iter_end = self.end
        if self.start <= canvas.display_start and self.repeat_days is not None and self.repeat_days > 0:
            skip_periods = (canvas.display_start - self.start) // timedelta(days=self.repeat_days) if self.repeat_days else 0
            iter_start += skip_periods * timedelta(days=self.repeat_days)
            iter_end += skip_periods * timedelta(days=self.repeat_days)
        while iter_start < canvas.display_end:
            if self.valid_to is not None and iter_start.date() > self.valid_to.date():
                break
            rects = canvas.calculate_slot_rects(iter_start, iter_end, indent_occupied=True)
            for pos in rects:
                tooltip = f'{self.id}: {self.display_text()}: {self.comment}'
                canvas.create_rectangle(pos[0], pos[1], pos[2], pos[3], fill=color, outline=color, width=1, tags=["time_rule", str(self.id)])
                canvas.create_text(pos[0] + round(5 * canvas.x_factor), pos[1] + round(3 * canvas.y_factor), anchor="nw", text=tooltip, 
                                   width=canvas.col_width - round(20 * canvas.y_factor), font=(None, round(12 * canvas.y_factor)))

            if self.repeat_days is None or self.repeat_days == 0:
                break
            iter_start += timedelta(days=self.repeat_days)
            iter_end += timedelta(days=self.repeat_days)

    def update_selection(self, canvas):
                # Remove existing drag rectangle if any
        canvas.delete("drag_rect")
        rects = canvas.calculate_slot_rects(self.start, self.end)
        for rect in rects:
            canvas.create_rectangle(rect[0], rect[1], rect[2], rect[3], outline="blue", width=3, dash=(6, 3), tags="drag_rect")