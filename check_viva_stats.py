import sqlite3

db_path = r'd:\crop-stress-detection\backend\instance\crop_system_v2.db'
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Detections table structure
cur.execute("PRAGMA table_info(detections)")
cols = cur.fetchall()
print("=== DETECTIONS TABLE COLUMNS ===")
for c in cols:
    print(f"  {c[1]} ({c[2]})")

print()

# Sample row
cur.execute("SELECT * FROM detections LIMIT 2")
rows = cur.fetchall()
print("=== SAMPLE ROWS ===")
for r in rows:
    print(r)

print()

# Disease / prediction breakdown
cur.execute("SELECT disease, COUNT(*) FROM detections GROUP BY disease ORDER BY COUNT(*) DESC")
rows = cur.fetchall()
if not rows:
    # try different column name
    cur.execute("PRAGMA table_info(detections)")
    cols2 = [c[1] for c in cur.fetchall()]
    print("Column names:", cols2)
else:
    print("=== DISEASE BREAKDOWN (from detections) ===")
    total = 0
    for r in rows:
        print(f"  {r[0]}: {r[1]}")
        total += r[1]
    print(f"  TOTAL: {total}")

print()

# Try different column names for disease
for col_try in ['disease', 'prediction', 'predicted_class', 'result', 'label', 'class_name', 'disease_name']:
    try:
        cur.execute(f"SELECT {col_try}, COUNT(*) FROM detections GROUP BY {col_try} ORDER BY COUNT(*) DESC")
        rows = cur.fetchall()
        print(f"=== BREAKDOWN by '{col_try}' ===")
        total = 0
        for r in rows:
            print(f"  {r[0]}: {r[1]}")
            total += r[1]
        print(f"  TOTAL: {total}")
        break
    except:
        pass

conn.close()
