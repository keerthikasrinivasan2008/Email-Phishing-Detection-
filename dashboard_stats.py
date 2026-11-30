from datetime import datetime, timedelta

import database as db


def get_dashboard_data(user_id):
    """Collects every number the dashboard needs for one user."""
    conn = db.get_connection()
    try:
        totals = conn.execute(
            """SELECT COUNT(*) AS total,
                      COALESCE(SUM(CASE WHEN prediction = 'Phishing' THEN 1 ELSE 0 END), 0) AS phishing,
                      COALESCE(SUM(CASE WHEN prediction = 'Safe' THEN 1 ELSE 0 END), 0) AS safe,
                      COALESCE(AVG(phishing_probability), 0) AS average_score
               FROM scans WHERE user_id = ?""",
            (user_id,),
        ).fetchone()

        levels = conn.execute(
            """SELECT
                 COALESCE(SUM(CASE WHEN phishing_probability >= 70 THEN 1 ELSE 0 END), 0) AS high,
                 COALESCE(SUM(CASE WHEN phishing_probability >= 40 AND phishing_probability < 70
                              THEN 1 ELSE 0 END), 0) AS suspicious,
                 COALESCE(SUM(CASE WHEN phishing_probability < 40 THEN 1 ELSE 0 END), 0) AS low
               FROM scans WHERE user_id = ?""",
            (user_id,),
        ).fetchone()

        start_day = (datetime.now() - timedelta(days=6)).strftime("%Y-%m-%d")
        day_rows = conn.execute(
            """SELECT substr(scanned_at, 1, 10) AS day, COUNT(*) AS count
               FROM scans
               WHERE user_id = ? AND substr(scanned_at, 1, 10) >= ?
               GROUP BY substr(scanned_at, 1, 10)""",
            (user_id, start_day),
        ).fetchall()
    finally:
        conn.close()

    # Build the last 7 days in order, filling days with no scans with zero
    counts_by_day = {row["day"]: row["count"] for row in day_rows}
    labels, counts = [], []
    for days_ago in range(6, -1, -1):
        day = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
        labels.append(day[5:])  # shows as MM-DD
        counts.append(counts_by_day.get(day, 0))

    return {
        "total": totals["total"],
        "phishing": totals["phishing"],
        "safe": totals["safe"],
        "average_score": round(totals["average_score"], 1),
        "risk_levels": {
            "High risk": levels["high"],
            "Suspicious": levels["suspicious"],
            "Low risk": levels["low"],
        },
        "daily_labels": labels,
        "daily_counts": counts,
    }