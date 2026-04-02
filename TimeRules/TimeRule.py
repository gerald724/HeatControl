from datetime import datetime, timedelta
from Database import get_database

from BerlinTimeZone import timestampFromDB

work_option_colors = {"work": "#a1e0b1", "no_work": "#a0b9f0"}

def get_all_worktime_rules(chiro_name):
    db = get_database()
    cur = db.conn.cursor()
    cur.execute(
        """
        SELECT rowid, chiro, start, end, work, repeat, valid_to, comment
        FROM worktime_rules
        WHERE chiro = ?
        """,
        (chiro_name,)
    )
    rules = []
    for row in cur:
        rule = WorkTimeRule()
        rule.from_row(row)
        rules.append(rule)
    rules.sort(key=lambda r: (not r.work, r.start))  # Arbeitszeiten zuerst, da das Array beim Eintragen in die Map erst die Arbeitszeiten auf 1 setzt 
                                                 # und hinterher die Freizeiten dort wieder eine 0 eintragen müssen - dann nach Startzeit sortieren
    return rules

def get_last_worktime_update(chiro_name):
    db = get_database()
    cur = db.conn.cursor()
    cur.execute(
        """
        SELECT MAX(last_modified), COUNT(id)
        FROM worktime_rules
        WHERE chiro = ?
        """,
        (chiro_name,)
    )
    row = cur.fetchone()
    if row and row[0]:
        return datetime.fromisoformat(row[0]), row[1]
    return None, 0


class TimeRule:
    def __init__(self):
        self.id = None
        self.chiro = None
        self.start = None
        self.end = None
        self.work = None
        self.repeat_days = None
        self.valid_to = None
        self.comment = None

    def clear(self):
        self.__init__()

    def valid(self):
        return self.id is not None and self.id > 0

    def create_table(self):
        db = get_database()
        cur = db.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS worktime_rules (
                id INTEGER PRIMARY KEY,
                chiro TEXT NOT NULL,
                start TEXT NOT NULL,
                end TEXT NOT NULL,
                work BOOLEAN NOT NULL,
                repeat INT,
                valid_to TEXT,
                comment TEXT NOT NULL,
                last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    def load_from_db(self, id):
        db = get_database()
        cur = db.conn.cursor()
        cur.execute(
            """
            SELECT id, chiro, start, end, work, repeat, valid_to, comment
            FROM worktime_rules
            WHERE rowid = ?
            """,
            (id,)
        )
        row = cur.fetchone()
        if row:
            self.from_row(row)

    def from_row(self, row):
        db = get_database()
        self.id = row[0]
        self.chiro = db.chiros[row[1]]
        self.start = timestampFromDB(row[2])
        self.end = timestampFromDB(row[3])
        self.work = bool(row[4])
        self.repeat_days = row[5]
        self.valid_to = timestampFromDB(row[6])
        self.comment = row[7]

    def to_db_row(self):
        return (
            self.chiro.name,
            self.start,
            self.end,
            int(self.work),
            self.repeat_days,
            self.valid_to,
            self.comment
        )   
    
    def update_in_db(self):
        db = get_database()
        cur = db.conn.cursor()
        if self.id is None:
            cur.execute(
                """
                INSERT INTO worktime_rules (chiro, start, end, work, repeat, valid_to, comment)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                self.to_db_row()
            )
            self.id = cur.lastrowid
        else:
            cur.execute(
                """
                UPDATE worktime_rules
                SET chiro = ?, start = ?, end = ?, work = ?, repeat = ?, valid_to = ?, comment = ?, last_modified = CURRENT_TIMESTAMP
                WHERE rowid = ?
                """,
                self.to_db_row() + (self.id,)
            )
        db.conn.commit()

    def delete_from_db(self):
        db = get_database()
        if self.id is not None:
            cur = db.conn.cursor()
            cur.execute(
                """
                DELETE FROM worktime_rules
                WHERE rowid = ?
                """,
                (self.id,)
            )
            db.conn.commit()
            self.id = None

    def apply_to_availability_map(self, av_map):
        if self.repeat_days is None or self.repeat_days == 0:
            av_map.set_available(from_dt=self.start, to_dt=self.end, available=self.work)
        else:
            av_map.set_available(from_dt=self.start, to_dt=self.end, available=self.work, repeat_every_x_days=self.repeat_days, limit_date=self.valid_to)

    def show_worktime(self, canvas):
        color = work_option_colors["work" if self.work else "no_work"]
        iter_start = self.start         # todo: Startpunkt berechnen und nicht über Iteration erreichen
        iter_end = self.end
        if self.start <= canvas.display_start and self.repeat_days is not None and self.repeat_days > 0:
            skip_periods = (canvas.display_start - self.start) // timedelta(days=self.repeat_days) if self.repeat_days else 0
            iter_start += skip_periods * timedelta(days=self.repeat_days)
            iter_end += skip_periods * timedelta(days=self.repeat_days)
        while iter_start < canvas.display_end:
            if self.valid_to is not None and iter_start.date() > self.valid_to.date():
                break
            rects = canvas.calculate_slot_rects(iter_start, iter_end)
            for pos in rects:
                tooltip = f'{self.id}: {self.chiro.name}: {self.comment}'
                canvas.create_rectangle(pos[0], pos[1], pos[2], pos[3], fill=color, outline=color, width=1, tags=["worktime_rule", str(self.id)])
                canvas.create_text(pos[0] + round(5 * canvas.x_factor), pos[1] + round(3 * canvas.y_factor), anchor="nw", text=tooltip, 
                                   width=canvas.col_width - round(20 * canvas.y_factor), font=(None, round(10 * canvas.y_factor)))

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