from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify
)

from flask_mysqldb import MySQL
import MySQLdb.cursors
from config import *

import os

app = Flask(__name__)

# =====================================================
# KONFIGURASI
# =====================================================

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "kunci_rahasia_default"
)

app.config["MYSQL_HOST"] = "127.0.0.1"
app.config["MYSQL_USER"] = "flask"
app.config["MYSQL_PASSWORD"] = "flask123"
app.config["MYSQL_DB"] = "smart_irrigation"

mysql = MySQL(app)

# =====================================================
# STATUS KONTROL POMPA
# =====================================================

mode_pompa = "AUTO"
perintah_manual = "OFF"


# =====================================================
# LOGIN
# =====================================================

@app.route("/", methods=["GET", "POST"])
def login():

    if "login" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        cursor = mysql.connection.cursor(
            MySQLdb.cursors.DictCursor
        )

        cursor.execute("""
            SELECT *
            FROM users
            WHERE username=%s
            AND password=%s
        """, (username, password))

        user = cursor.fetchone()
        cursor.close()

        if user:

            session["login"] = True
            session["id"] = user["id"]
            session["nama"] = user["nama"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            flash("Login berhasil.", "success")

            return redirect(url_for("dashboard"))

        flash("Username atau Password salah.", "danger")

    return render_template("login.html")


# =====================================================
# DASHBOARD
# =====================================================

@app.route("/dashboard")
def dashboard():

    if "login" not in session:
        return redirect(url_for("login"))

    cursor = mysql.connection.cursor(
        MySQLdb.cursors.DictCursor
    )

    # Data terbaru
    cursor.execute("""
        SELECT *
        FROM sensor_data
        ORDER BY id DESC
        LIMIT 1
    """)

    terbaru = cursor.fetchone()

    # Semua data sensor
    cursor.execute("""
        SELECT *
        FROM sensor_data
        ORDER BY id DESC
    """)

    sensor = cursor.fetchall()

    # Total monitoring
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM sensor_data
    """)

    total = cursor.fetchone()["total"]

    # Pengaturan kelembapan
    cursor.execute("""
        SELECT batas_min, batas_max
        FROM settings
        WHERE id=1
    """)

    setting = cursor.fetchone()

    cursor.close()

    return render_template(
        "dashboard.html",
        nama=session["nama"],
        terbaru=terbaru,
        sensor=sensor,
        total=total,
        setting=setting
    )


# =====================================================
# MONITORING
# =====================================================

@app.route("/monitoring")
def monitoring():

    if "login" not in session:
        return redirect(url_for("login"))

    return render_template(
        "monitoring.html",
        nama=session["nama"]
    )


# =====================================================
# RIWAYAT + PAGINATION
# =====================================================

@app.route("/history")
def history():

    if "login" not in session:
        return redirect(url_for("login"))

    page = request.args.get(
        "page",
        1,
        type=int
    )

    per_page = 10
    offset = (page - 1) * per_page

    cursor = mysql.connection.cursor(
        MySQLdb.cursors.DictCursor
    )

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM sensor_data
    """)

    result = cursor.fetchone()
    total_data = result["total"]

    cursor.execute("""
        SELECT *
        FROM sensor_data
        ORDER BY id DESC
        LIMIT %s OFFSET %s
    """, (per_page, offset))

    sensor = cursor.fetchall()
    cursor.close()

    total_pages = (
        total_data + per_page - 1
    ) // per_page

    return render_template(
        "history.html",
        sensor=sensor,
        page=page,
        total_pages=total_pages,
        total_data=total_data
    )


# =====================================================
# PENGATURAN
# =====================================================

@app.route("/settings", methods=["GET", "POST"])
def settings():

    if "login" not in session:
        return redirect(url_for("login"))

    cursor = mysql.connection.cursor(
        MySQLdb.cursors.DictCursor
    )

    if request.method == "POST":

        batas_min = request.form.get("batas_min")
        batas_max = request.form.get("batas_max")

        try:

            batas_min = int(batas_min)
            batas_max = int(batas_max)

            if batas_min < 0 or batas_min > 100:

                flash(
                    "Batas minimum harus antara 0 sampai 100.",
                    "danger"
                )

                return redirect(url_for("settings"))

            if batas_max < 0 or batas_max > 100:

                flash(
                    "Batas maksimum harus antara 0 sampai 100.",
                    "danger"
                )

                return redirect(url_for("settings"))

            if batas_min >= batas_max:

                flash(
                    "Batas minimum harus lebih kecil dari batas maksimum.",
                    "danger"
                )

                return redirect(url_for("settings"))

            cursor.execute("""
                UPDATE settings
                SET batas_min=%s,
                    batas_max=%s
                WHERE id=1
            """, (batas_min, batas_max))

            mysql.connection.commit()

            flash(
                "Pengaturan berhasil disimpan!",
                "success"
            )

            return redirect(url_for("settings"))

        except ValueError:

            flash(
                "Masukkan angka yang valid.",
                "danger"
            )

            return redirect(url_for("settings"))

    cursor.execute("""
        SELECT *
        FROM settings
        WHERE id=1
    """)

    setting = cursor.fetchone()
    cursor.close()

    return render_template(
        "settings.html",
        setting=setting
    )


# =====================================================
# LOGOUT
# =====================================================

@app.route("/logout")
def logout():

    session.clear()

    flash("Berhasil logout.", "info")

    return redirect(url_for("login"))


# =====================================================
# API STATUS
# =====================================================

@app.route("/api/status", methods=["GET"])
def api_status():

    try:

        cursor = mysql.connection.cursor()

        cursor.execute("SELECT 1")
        cursor.fetchone()

        cursor.close()

        return jsonify({
            "status": "success",
            "server": "online",
            "database": "connected",
            "api": "ready"
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# =====================================================
# API DATA TERBARU
# =====================================================

@app.route("/api/latest", methods=["GET"])
def api_latest():

    cursor = mysql.connection.cursor(
        MySQLdb.cursors.DictCursor
    )

    cursor.execute("""
        SELECT *
        FROM sensor_data
        ORDER BY id DESC
        LIMIT 1
    """)

    data = cursor.fetchone()
    cursor.close()

    if data:
        return jsonify(data)

    return jsonify({
        "status": "error",
        "message": "Belum ada data."
    }), 404


# =====================================================
# API HISTORY
# =====================================================

@app.route("/api/history", methods=["GET"])
def api_history():

    cursor = mysql.connection.cursor(
        MySQLdb.cursors.DictCursor
    )

    cursor.execute("""
        SELECT *
        FROM sensor_data
        ORDER BY id DESC
    """)

    data = cursor.fetchall()
    cursor.close()

    return jsonify(data)


# =====================================================
# API DASHBOARD REALTIME
# =====================================================

@app.route("/api/dashboard", methods=["GET"])
def api_dashboard():

    cursor = mysql.connection.cursor(
        MySQLdb.cursors.DictCursor
    )

    cursor.execute("""
        SELECT *
        FROM sensor_data
        ORDER BY id DESC
        LIMIT 1
    """)

    terbaru = cursor.fetchone()

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM sensor_data
    """)

    total = cursor.fetchone()["total"]

    cursor.close()

    if terbaru:

        return jsonify({
            "kelembapan": terbaru["kelembapan"],
            "status_pompa": terbaru["status_pompa"],
            "waktu": str(terbaru["waktu"]),
            "total": total
        })

    return jsonify({
        "kelembapan": 0,
        "status_pompa": "OFF",
        "waktu": "-",
        "total": 0
    })


# =====================================================
# API SETTINGS
# =====================================================

@app.route("/api/settings", methods=["GET"])
def api_settings():

    try:

        cursor = mysql.connection.cursor(
            MySQLdb.cursors.DictCursor
        )

        cursor.execute("""
            SELECT batas_min, batas_max
            FROM settings
            WHERE id=1
        """)

        setting = cursor.fetchone()
        cursor.close()

        if not setting:

            return jsonify({
                "status": "error",
                "message": "Pengaturan belum tersedia."
            }), 404

        return jsonify({
            "status": "success",
            "batas_min": setting["batas_min"],
            "batas_max": setting["batas_max"]
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# =====================================================
# API KONTROL POMPA AUTO / MANUAL
# =====================================================

# GET: Dibaca oleh ESP32 dan dashboard
@app.route("/api/control", methods=["GET"])
def api_control_get():

    try:

        cursor = mysql.connection.cursor(
            MySQLdb.cursors.DictCursor
        )

        cursor.execute("""
            SELECT batas_min, batas_max
            FROM settings
            WHERE id=1
        """)

        setting = cursor.fetchone()
        cursor.close()

        batas_min = setting["batas_min"] if setting else 30
        batas_max = setting["batas_max"] if setting else 60

        return jsonify({
            "status": "success",
            "mode": mode_pompa,
            "manual_status": perintah_manual,
            "batas_min": batas_min,
            "batas_max": batas_max
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# POST: Digunakan website untuk mengubah mode
@app.route("/api/control", methods=["POST"])
def api_control_post():

    global mode_pompa, perintah_manual

    if "login" not in session:

        return jsonify({
            "status": "error",
            "message": "Silakan login terlebih dahulu."
        }), 401

    data = request.get_json(silent=True) or {}

    mode = data.get("mode")
    status = data.get("manual_status")

    if mode not in ["AUTO", "MANUAL"]:

        return jsonify({
            "status": "error",
            "message": "Mode harus AUTO atau MANUAL."
        }), 400

    if mode == "MANUAL":

        if status not in ["ON", "OFF"]:

            return jsonify({
                "status": "error",
                "message": "Perintah manual harus ON atau OFF."
            }), 400

        perintah_manual = status

    mode_pompa = mode

    return jsonify({
        "status": "success",
        "message": "Kontrol pompa berhasil diperbarui.",
        "mode": mode_pompa,
        "manual_status": perintah_manual
    })


# =====================================================
# API SENSOR (POST)
# =====================================================

@app.route("/api/sensor", methods=["POST"])
def api_sensor():

    try:

        if request.is_json:

            data = request.get_json()

            kelembapan = data.get("kelembapan")
            status_pompa = data.get("status_pompa")

        else:

            kelembapan = request.form.get("kelembapan")
            status_pompa = request.form.get("status_pompa")

        if kelembapan is None or status_pompa is None:

            return jsonify({
                "status": "error",
                "message": "Data tidak lengkap."
            }), 400

        kelembapan = int(kelembapan)

        if not 0 <= kelembapan <= 100:

            return jsonify({
                "status": "error",
                "message": "Kelembapan harus antara 0 sampai 100."
            }), 400

        if status_pompa not in ["ON", "OFF"]:

            return jsonify({
                "status": "error",
                "message": "Status pompa harus ON atau OFF."
            }), 400

        cursor = mysql.connection.cursor()

        cursor.execute("""
            INSERT INTO sensor_data
            (kelembapan, status_pompa)
            VALUES (%s, %s)
        """, (kelembapan, status_pompa))

        mysql.connection.commit()

        last_id = cursor.lastrowid
        cursor.close()

        return jsonify({
            "status": "success",
            "message": "Data berhasil disimpan",
            "id": last_id,
            "kelembapan": kelembapan,
            "status_pompa": status_pompa
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# =====================================================
# ERROR 404
# =====================================================

@app.errorhandler(404)
def page_not_found(e):

    return render_template("404.html"), 404


# =====================================================
# ERROR 500
# =====================================================

@app.errorhandler(500)
def internal_error(e):

    return jsonify({
        "status": "error",
        "message": "Internal Server Error"
    }), 500


# =====================================================
# MENJALANKAN FLASK
# =====================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5008,
        debug=False
    )
