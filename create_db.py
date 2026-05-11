import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="supplies_db",
    user="admin",
    password="admin123"
)
cur = conn.cursor()

# ── Таблиці ────────────────────────────────────────────────────────────────

cur.execute("""
CREATE TABLE IF NOT EXISTS postachalnyky (
    kod_postachalnika SERIAL PRIMARY KEY,
    nazva_kompanii    VARCHAR(100) NOT NULL,
    kontaktna_osoba   VARCHAR(100) NOT NULL,
    telefon           VARCHAR(20)  NOT NULL CHECK (telefon ~ '^\\+?[0-9\\-\\(\\) ]{7,20}$'),
    rozrahunkovyi_rahunok VARCHAR(30) NOT NULL
);
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS materialy (
    kod_materialu SERIAL PRIMARY KEY,
    nazva_materialu VARCHAR(100) NOT NULL CHECK (nazva_materialu IN ('деревина', 'лак', 'сталеві деталі')),
    tsina           NUMERIC(10,2) NOT NULL CHECK (tsina > 0)
);
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS postavky (
    nomer_postavky  SERIAL PRIMARY KEY,
    data_postavky   DATE         NOT NULL,
    kod_postachalnika INTEGER    NOT NULL REFERENCES postachalnyky(kod_postachalnika),
    kod_materialu   INTEGER      NOT NULL REFERENCES materialy(kod_materialu),
    kilkist_dniv    INTEGER      NOT NULL CHECK (kilkist_dniv BETWEEN 1 AND 7),
    kilkist_materialiv NUMERIC(10,2) NOT NULL CHECK (kilkist_materialiv > 0)
);
""")

# ── Дані: постачальники ────────────────────────────────────────────────────

cur.execute("DELETE FROM postavky; DELETE FROM materialy; DELETE FROM postachalnyky;")

cur.executemany("""
INSERT INTO postachalnyky (nazva_kompanii, kontaktna_osoba, telefon, rozrahunkovyi_rahunok)
VALUES (%s, %s, %s, %s)
""", [
    ('ТОВ "ЛісоПром"',     'Іваненко Олег Петрович',   '+38(044)123-45-67', 'UA123456789012345678901234567'),
    ('ПП "МеталСтар"',     'Коваль Андрій Миколайович', '+38(067)234-56-78', 'UA234567890123456789012345678'),
    ('ТОВ "ХімТрейд"',     'Бондаренко Світлана Іванівна', '+38(050)345-67-89', 'UA345678901234567890123456789'),
    ('ПрАТ "БудПостач"',   'Мельник Василь Олексійович', '+38(093)456-78-90', 'UA456789012345678901234567890'),
])

# ── Дані: матеріали ────────────────────────────────────────────────────────

cur.executemany("""
INSERT INTO materialy (nazva_materialu, tsina) VALUES (%s, %s)
""", [
    ('деревина',       850.00),
    ('лак',            320.00),
    ('сталеві деталі', 1450.00),
])

# ── Дані: поставки (22 записи) ─────────────────────────────────────────────

cur.executemany("""
INSERT INTO postavky (data_postavky, kod_postachalnika, kod_materialu, kilkist_dniv, kilkist_materialiv)
VALUES (%s, %s, %s, %s, %s)
""", [
    ('2024-01-05', 1, 1, 2,  150),
    ('2024-01-10', 2, 3, 1,   80),
    ('2024-01-15', 3, 2, 3,  200),
    ('2024-01-20', 4, 1, 2,  120),
    ('2024-02-01', 1, 2, 1,  300),
    ('2024-02-05', 2, 1, 3,   90),
    ('2024-02-10', 3, 3, 2,   60),
    ('2024-02-15', 4, 2, 1,  250),
    ('2024-02-20', 1, 3, 4,   40),
    ('2024-03-01', 2, 2, 2,  180),
    ('2024-03-05', 3, 1, 1,  100),
    ('2024-03-10', 4, 3, 3,   70),
    ('2024-03-15', 1, 1, 2,  130),
    ('2024-03-20', 2, 3, 1,   50),
    ('2024-04-01', 3, 2, 5,  220),
    ('2024-04-05', 4, 1, 2,  110),
    ('2024-04-10', 1, 2, 3,  280),
    ('2024-04-15', 2, 1, 1,  160),
    ('2024-04-20', 3, 3, 2,   90),
    ('2024-05-01', 4, 2, 1,  310),
    ('2024-05-05', 1, 3, 3,   55),
    ('2024-05-10', 2, 1, 2,  140),
])

conn.commit()
cur.close()
conn.close()
print("БД успішно створена та заповнена!")