import configparser
import psycopg2
from psycopg2.extras import RealDictCursor


class Database:
    def __init__(self, config_path="config.ini"):
        cfg = configparser.ConfigParser()
        cfg.read(config_path, encoding="utf-8")
        self.params = {
            "host": cfg.get("database", "host"),
            "port": cfg.getint("database", "port"),
            "dbname": cfg.get("database", "dbname"),
            "user": cfg.get("database", "user"),
            "password": cfg.get("database", "password"),
            "client_encoding": "UTF8",  # <-- добавить
        }
        self.conn = None

    def connect(self):
        self.conn = psycopg2.connect(**self.params)
        self.conn.autocommit = False

    def close(self):
        if self.conn:
            self.conn.close()

    def cursor(self):
        return self.conn.cursor(cursor_factory=RealDictCursor)

    def query(self, sql, params=None):
        with self.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()

    def execute(self, sql, params=None):
        with self.cursor() as cur:
            cur.execute(sql, params or ())
        self.conn.commit()

    def call_proc(self, sql, params=None):
        with self.cursor() as cur:
            cur.execute(sql, params or ())
            result = cur.fetchone()
        self.conn.commit()
        return result

    def calculate_tariff(self, cargo_id, wagon_type_id, distance):
        """Расчёт провозной платы по тарифной схеме."""
        row = self.query(
            """SELECT rate FROM tariff
               WHERE cargo_id=%s AND wagon_type_id=%s AND distance<=%s
               ORDER BY distance DESC LIMIT 1""",
            (cargo_id, wagon_type_id, distance),
        )
        if not row:
            return None
        return float(row[0]["rate"]) * distance / 100.0