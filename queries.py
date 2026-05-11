import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="supplies_db",
    user="admin",
    password="admin123"
)
cur = conn.cursor()

def print_table(title, cur, query, params=None):
    """Виводить результат запиту у форматованому вигляді."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print('='*70)
    if params:
        cur.execute(query, params)
    else:
        cur.execute(query)
    rows = cur.fetchall()
    cols = [desc[0] for desc in cur.description]
    # Ширина кожного стовпця
    widths = [max(len(str(col)), max((len(str(r[i])) for r in rows), default=0))
              for i, col in enumerate(cols)]
    fmt = "  " + "  ".join(f"{{:<{w}}}" for w in widths)
    print(fmt.format(*cols))
    print("  " + "  ".join("-" * w for w in widths))
    for row in rows:
        print(fmt.format(*[str(v) for v in row]))
    print(f"  Рядків: {len(rows)}")

# ── 1. Всі таблиці ─────────────────────────────────────────────────────────

print_table("ТАБЛИЦЯ: postachalnyky (Постачальники)", cur,
    "SELECT * FROM postachalnyky ORDER BY kod_postachalnika")

print_table("ТАБЛИЦЯ: materialy (Матеріали)", cur,
    "SELECT * FROM materialy ORDER BY kod_materialu")

print_table("ТАБЛИЦЯ: postavky (Поставки)", cur,
    "SELECT * FROM postavky ORDER BY nomer_postavky")

# ── 2. Запити ──────────────────────────────────────────────────────────────

# Запит 1: Поставки за 3 або менше днів, відсортовані за назвою постачальника
print_table(
    "ЗАПИТ 1: Поставки за 3 або менше днів (сортування за назвою постачальника)",
    cur, """
    SELECT p.nomer_postavky,
           p.data_postavky,
           ps.nazva_kompanii,
           m.nazva_materialu,
           p.kilkist_dniv,
           p.kilkist_materialiv
    FROM postavky p
    JOIN postachalnyky ps ON p.kod_postachalnika = ps.kod_postachalnika
    JOIN materialy m ON p.kod_materialu = m.kod_materialu
    WHERE p.kilkist_dniv <= 3
    ORDER BY ps.nazva_kompanii
""")

# Запит 2: Сума до сплати за кожну поставку (обчислювальне поле)
print_table(
    "ЗАПИТ 2: Сума до сплати за кожну поставку",
    cur, """
    SELECT p.nomer_postavky,
           p.data_postavky,
           ps.nazva_kompanii,
           m.nazva_materialu,
           p.kilkist_materialiv,
           m.tsina,
           ROUND(p.kilkist_materialiv * m.tsina, 2) AS suma_do_splaty
    FROM postavky p
    JOIN postachalnyky ps ON p.kod_postachalnika = ps.kod_postachalnika
    JOIN materialy m ON p.kod_materialu = m.kod_materialu
    ORDER BY p.nomer_postavky
""")

# Запит 3: Поставки обраного матеріалу (запит з параметром)
material = 'деревина'
print_table(
    f"ЗАПИТ 3: Всі поставки матеріалу '{material}' (запит з параметром)",
    cur, """
    SELECT p.nomer_postavky,
           p.data_postavky,
           ps.nazva_kompanii,
           m.nazva_materialu,
           p.kilkist_dniv,
           p.kilkist_materialiv
    FROM postavky p
    JOIN postachalnyky ps ON p.kod_postachalnika = ps.kod_postachalnika
    JOIN materialy m ON p.kod_materialu = m.kod_materialu
    WHERE m.nazva_materialu = %s
    ORDER BY p.data_postavky
""", (material,))

# Запит 4: Кількість кожного матеріалу від кожного постачальника (перехресний)
print_table(
    "ЗАПИТ 4: Кількість кожного матеріалу від кожного постачальника (перехресний)",
    cur, """
    SELECT ps.nazva_kompanii,
           SUM(CASE WHEN m.nazva_materialu = 'деревина'       THEN p.kilkist_materialiv ELSE 0 END) AS deryvyna,
           SUM(CASE WHEN m.nazva_materialu = 'лак'            THEN p.kilkist_materialiv ELSE 0 END) AS lak,
           SUM(CASE WHEN m.nazva_materialu = 'сталеві деталі' THEN p.kilkist_materialiv ELSE 0 END) AS stalevi_detali
    FROM postavky p
    JOIN postachalnyky ps ON p.kod_postachalnika = ps.kod_postachalnika
    JOIN materialy m ON p.kod_materialu = m.kod_materialu
    GROUP BY ps.nazva_kompanii
    ORDER BY ps.nazva_kompanii
""")

# Запит 5: Загальна кількість кожного матеріалу (підсумковий)
print_table(
    "ЗАПИТ 5: Загальна кількість кожного матеріалу (підсумковий)",
    cur, """
    SELECT m.nazva_materialu,
           SUM(p.kilkist_materialiv) AS zagalna_kilkist
    FROM postavky p
    JOIN materialy m ON p.kod_materialu = m.kod_materialu
    GROUP BY m.nazva_materialu
    ORDER BY m.nazva_materialu
""")

# Запит 6: Кількість поставок від кожного постачальника (підсумковий)
print_table(
    "ЗАПИТ 6: Кількість поставок від кожного постачальника (підсумковий)",
    cur, """
    SELECT ps.nazva_kompanii,
           COUNT(p.nomer_postavky) AS kilkist_postavok
    FROM postachalnyky ps
    LEFT JOIN postavky p ON ps.kod_postachalnika = p.kod_postachalnika
    GROUP BY ps.nazva_kompanii
    ORDER BY kilkist_postavok DESC
""")

cur.close()
conn.close()
print(f"\n{'='*70}")
print("  Виконання завершено.")
print('='*70)