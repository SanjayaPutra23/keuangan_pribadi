import os


class Config:
    SECRET_KEY = os.urandom(24)
    MYSQL_HOST = "localhost"
    MYSQL_PORT = 3307
    MYSQL_USER = "root"  # Sesuaikan username database
    MYSQL_PASSWORD = ""  # Sesuaikan password database
    MYSQL_DB = "keuangan_pribadi_db"
