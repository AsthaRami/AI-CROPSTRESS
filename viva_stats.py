import sqlite3

db = r'd:\crop-stress-detection\backend\instance\crop_system_v2.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# Total detections
cur.execute("SELECT COUNT(*) FROM detections")
total = cur.fetchone()[0]
print(f"Total Detections (Leaf Scans): {total}")

# Unique image paths
cur.execute("SELECT COUNT(DISTINCT image_path) FROM detections")
unique_imgs = cur.fetchone()[0]
print(f"Unique Leaf Images: {unique_imgs}")

# Disease/stress breakdown
cur.execute("SELECT stress_type, COUNT(*) FROM detections GROUP BY stress_type ORDER BY COUNT(*) DESC")
rows = cur.fetchall()
print("\nDisease Breakdown:")
for r in rows:
    print(f"  {r[0]}: {r[1]}")

# Severity breakdown
cur.execute("SELECT severity, COUNT(*) FROM detections GROUP BY severity ORDER BY COUNT(*) DESC")
rows2 = cur.fetchall()
print("\nSeverity Breakdown:")
for r in rows2:
    print(f"  {r[0]}: {r[1]}")

# Users
cur.execute("SELECT COUNT(*) FROM users")
users = cur.fetchone()[0]
print(f"\nTotal Registered Users: {users}")

# Alerts
cur.execute("SELECT COUNT(*) FROM alerts")
alerts = cur.fetchone()[0]
print(f"Total Alerts Generated: {alerts}")

conn.close()
