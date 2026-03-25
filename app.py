from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import os
from werkzeug.utils import secure_filename
from geopy.distance import geodesic

app = Flask(__name__)
app.secret_key = "cattle-care-secret-key"

DATABASE = "cattle_care.db"
UPLOAD_FOLDER = "static/uploads"
PRESCRIPTION_FOLDER = "static/prescriptions"

ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg"}
ALLOWED_PRESCRIPTION_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "doc", "docx"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["PRESCRIPTION_FOLDER"] = PRESCRIPTION_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PRESCRIPTION_FOLDER, exist_ok=True)

TRANSLATIONS = {
    "en": {
        "home": "Home",
        "login": "Login",
        "register": "Register",
        "logout": "Logout",
        "full_name": "Full Name",
        "phone_number": "Phone Number",
        "password": "Password",
        "confirm_password": "Confirm Password",
        "select_role": "Select Role",
        "farmer": "Farmer",
        "doctor": "Doctor",
        "language": "Language",
        "already_account": "Already have an account?",
        "new_user": "New user?",
        "register_success": "Registration successful. Please login.",
        "phone_exists": "Phone number already registered.",
        "fill_all": "Please fill all fields.",
        "password_mismatch": "Password and confirm password do not match.",
        "invalid_login": "Invalid login details or role mismatch.",
        "hero_title": "Smart Cattle Care & Doctor Consultation",
        "hero_desc": "Manage animal health, nearest doctor matching, live location, prescriptions and medicine updates in one system."
    },
    "te": {
        "home": "హోమ్",
        "login": "లాగిన్",
        "register": "రిజిస్టర్",
        "logout": "లాగౌట్",
        "full_name": "పూర్తి పేరు",
        "phone_number": "ఫోన్ నెంబర్",
        "password": "పాస్‌వర్డ్",
        "confirm_password": "పాస్‌వర్డ్ మళ్లీ నమోదు చేయండి",
        "select_role": "రోల్ ఎంచుకోండి",
        "farmer": "రైతు",
        "doctor": "డాక్టర్",
        "language": "భాష",
        "already_account": "ఇప్పటికే ఖాతా ఉందా?",
        "new_user": "కొత్త యూజరా?",
        "register_success": "రిజిస్ట్రేషన్ విజయవంతం. దయచేసి లాగిన్ చేయండి.",
        "phone_exists": "ఈ ఫోన్ నెంబర్ ఇప్పటికే రిజిస్టర్ అయింది.",
        "fill_all": "దయచేసి అన్ని ఫీల్డ్స్ నింపండి.",
        "password_mismatch": "పాస్‌వర్డ్ మరియు కన్ఫర్మ్ పాస్‌వర్డ్ సరిపోలలేదు.",
        "invalid_login": "లాగిన్ వివరాలు తప్పు లేదా రోల్ సరిపోలలేదు.",
        "hero_title": "స్మార్ట్ పశు సంరక్షణ & డాక్టర్ కన్సల్టేషన్",
        "hero_desc": "జంతు ఆరోగ్యం, దగ్గరలో డాక్టర్, లైవ్ లొకేషన్, ప్రిస్క్రిప్షన్ మరియు మందుల వివరాలు ఒకే సిస్టంలో నిర్వహించండి."
    },
    "hi": {
        "home": "होम",
        "login": "लॉगिन",
        "register": "रजिस्टर",
        "logout": "लॉगआउट",
        "full_name": "पूरा नाम",
        "phone_number": "फ़ोन नंबर",
        "password": "पासवर्ड",
        "confirm_password": "पासवर्ड फिर से दर्ज करें",
        "select_role": "रोल चुनें",
        "farmer": "किसान",
        "doctor": "डॉक्टर",
        "language": "भाषा",
        "already_account": "क्या आपके पास पहले से खाता है?",
        "new_user": "नया उपयोगकर्ता?",
        "register_success": "रजिस्ट्रेशन सफल हुआ। कृपया लॉगिन करें।",
        "phone_exists": "यह फोन नंबर पहले से रजिस्टर्ड है।",
        "fill_all": "कृपया सभी फ़ील्ड भरें।",
        "password_mismatch": "पासवर्ड और कन्फर्म पासवर्ड मेल नहीं खाते।",
        "invalid_login": "लॉगिन विवरण गलत है या रोल मेल नहीं खाता।",
        "hero_title": "स्मार्ट कैटल केयर और डॉक्टर कंसल्टेशन",
        "hero_desc": "पशु स्वास्थ्य, नज़दीकी डॉक्टर, लाइव लोकेशन, प्रिस्क्रिप्शन और दवा अपडेट एक ही सिस्टम में संभालें।"
    }
}


def get_lang():
    return session.get("lang", "en")


def t(key):
    lang = get_lang()
    return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)


@app.context_processor
def inject_globals():
    return {
        "t": t,
        "current_lang": get_lang()
    }


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def column_exists(table_name, column_name):
    conn = get_db_connection()
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    conn.close()
    return any(row["name"] == column_name for row in rows)


def safe_add_column(table_name, column_sql):
    conn = get_db_connection()
    conn.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_sql}")
    conn.commit()
    conn.close()


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('Farmer', 'Doctor')),
        language TEXT DEFAULT 'en',
        specialization TEXT,
        experience TEXT,
        clinic_name TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS user_locations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL UNIQUE,
        latitude REAL,
        longitude REAL,
        address TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS consultations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        farmer_id INTEGER NOT NULL,
        doctor_id INTEGER,
        farmer_name TEXT,
        farmer_phone TEXT,
        village TEXT,
        animal_type TEXT,
        animal_count INTEGER,
        calves_count INTEGER,
        milk_per_day TEXT,
        animal_age TEXT,
        breed TEXT,
        pregnancy_status TEXT,
        vaccination_history TEXT,
        previous_issues TEXT,
        current_issue TEXT,
        doctor_questions TEXT,
        image_path TEXT,
        emergency_case TEXT,
        status TEXT DEFAULT 'Pending',
        follow_up_date TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_doctor_update TEXT,
        farmer_last_voice_played TEXT,
        FOREIGN KEY(farmer_id) REFERENCES users(id),
        FOREIGN KEY(doctor_id) REFERENCES users(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS prescriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        consultation_id INTEGER NOT NULL,
        doctor_id INTEGER NOT NULL,
        medicine_name TEXT,
        dosage TEXT,
        duration TEXT,
        instructions TEXT,
        prescription_file TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(consultation_id) REFERENCES consultations(id),
        FOREIGN KEY(doctor_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()

    if not column_exists("consultations", "last_doctor_update"):
        safe_add_column("consultations", "last_doctor_update TEXT")

    if not column_exists("consultations", "farmer_last_voice_played"):
        safe_add_column("consultations", "farmer_last_voice_played TEXT")


def allowed_file(filename, allowed_set):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_set


def get_user_location(user_id):
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM user_locations WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return row


def upsert_location(user_id, latitude, longitude, address=""):
    conn = get_db_connection()
    existing = conn.execute("SELECT id FROM user_locations WHERE user_id = ?", (user_id,)).fetchone()

    if existing:
        conn.execute("""
            UPDATE user_locations
            SET latitude = ?, longitude = ?, address = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (latitude, longitude, address, user_id))
    else:
        conn.execute("""
            INSERT INTO user_locations (user_id, latitude, longitude, address)
            VALUES (?, ?, ?, ?)
        """, (user_id, latitude, longitude, address))

    conn.commit()
    conn.close()


def calculate_distance(lat1, lon1, lat2, lon2):
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return None
    try:
        return round(geodesic((lat1, lon1), (lat2, lon2)).km, 2)
    except Exception:
        return None


def get_google_maps_link(lat, lon):
    if lat is None or lon is None:
        return None
    return f"https://www.google.com/maps?q={lat},{lon}"


def get_nearest_doctor(farmer_id):
    farmer_location = get_user_location(farmer_id)
    if not farmer_location:
        return None, None, None, None

    conn = get_db_connection()
    doctors = conn.execute("SELECT * FROM users WHERE role = 'Doctor'").fetchall()
    conn.close()

    nearest_doctor = None
    nearest_location = None
    min_distance = None

    for doctor in doctors:
        doctor_location = get_user_location(doctor["id"])
        if not doctor_location:
            continue

        dist = calculate_distance(
            farmer_location["latitude"], farmer_location["longitude"],
            doctor_location["latitude"], doctor_location["longitude"]
        )

        if dist is not None and (min_distance is None or dist < min_distance):
            min_distance = dist
            nearest_doctor = doctor
            nearest_location = doctor_location

    if nearest_doctor:
        return nearest_doctor, nearest_location, min_distance, get_google_maps_link(
            nearest_location["latitude"], nearest_location["longitude"]
        )

    return None, None, None, None


@app.route("/set_language", methods=["POST"])
def set_language():
    lang = request.form.get("lang", "en")
    print("LANG SET:", lang)

    if lang not in ["en", "te", "hi"]:
        lang = "en"

    session["lang"] = lang

    next_page = request.form.get("next_page")
    if not next_page:
        next_page = url_for("index")

    return redirect(next_page)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()
        role = request.form.get("role", "").strip()
        language = request.form.get("language", "en").strip()
        specialization = request.form.get("specialization", "").strip()
        experience = request.form.get("experience", "").strip()
        clinic_name = request.form.get("clinic_name", "").strip()

        session["lang"] = language

        if not all([name, phone, password, confirm_password, role]):
            flash(t("fill_all"))
            return redirect(url_for("register"))

        if password != confirm_password:
            flash(t("password_mismatch"))
            return redirect(url_for("register"))

        conn = get_db_connection()
        try:
            conn.execute("""
                INSERT INTO users (name, phone, password, role, language, specialization, experience, clinic_name)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (name, phone, password, role, language, specialization, experience, clinic_name))
            conn.commit()
            flash(t("register_success"))
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash(t("phone_exists"))
            return redirect(url_for("register"))
        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "").strip()
        role = request.form.get("role", "").strip()
        language = request.form.get("language", "en").strip()

        session["lang"] = language

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE phone = ? AND password = ? AND role = ?",
            (phone, password, role)
        ).fetchone()
        conn.close()

        if not user:
            flash(t("invalid_login"))
            return redirect(url_for("login"))

        session["user_id"] = user["id"]
        session["name"] = user["name"]
        session["phone"] = user["phone"]
        session["role"] = user["role"]
        session["lang"] = user["language"] if "language" in user.keys() else language

        if user["role"] == "Farmer":
            return redirect(url_for("farmer_dashboard"))
        else:
            return redirect(url_for("doctor_dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/update_location", methods=["POST"])
def update_location():
    if "user_id" not in session:
        return jsonify({"success": False, "message": "Not logged in"}), 401

    latitude = request.form.get("latitude")
    longitude = request.form.get("longitude")
    address = request.form.get("address", "").strip()

    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except (TypeError, ValueError):
        return jsonify({"success": False, "message": "Invalid location"}), 400

    upsert_location(session["user_id"], latitude, longitude, address)
    return jsonify({"success": True, "message": "Location updated successfully"})


@app.route("/farmer_dashboard", methods=["GET", "POST"])
def farmer_dashboard():
    if "user_id" not in session or session.get("role") != "Farmer":
        return redirect(url_for("login"))

    if request.method == "POST":
        village = request.form.get("village", "").strip()
        animal_type = request.form.get("animal_type", "").strip()
        animal_count = request.form.get("animal_count", "").strip()
        calves_count = request.form.get("calves_count", "").strip()
        milk_per_day = request.form.get("milk_per_day", "").strip()
        animal_age = request.form.get("animal_age", "").strip()
        breed = request.form.get("breed", "").strip()
        pregnancy_status = request.form.get("pregnancy_status", "").strip()
        vaccination_history = request.form.get("vaccination_history", "").strip()
        previous_issues = request.form.get("previous_issues", "").strip()
        current_issue = request.form.get("current_issue", "").strip()
        doctor_questions = request.form.get("doctor_questions", "").strip()
        emergency_case = request.form.get("emergency_case", "No").strip()

        image_path = ""
        file = request.files.get("image")

        if file and file.filename:
            if not allowed_file(file.filename, ALLOWED_IMAGE_EXTENSIONS):
                flash("Only png, jpg, jpeg image files are allowed.")
                return redirect(url_for("farmer_dashboard"))
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(save_path)
            image_path = save_path.replace("\\", "/")

        nearest_doctor, nearest_location, nearest_distance, _ = get_nearest_doctor(session["user_id"])
        doctor_id = nearest_doctor["id"] if nearest_doctor else None

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO consultations (
                farmer_id, doctor_id, farmer_name, farmer_phone, village, animal_type,
                animal_count, calves_count, milk_per_day, animal_age, breed,
                pregnancy_status, vaccination_history, previous_issues,
                current_issue, doctor_questions, image_path, emergency_case, status,
                last_doctor_update, farmer_last_voice_played
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session["user_id"], doctor_id, session["name"], session["phone"],
            village, animal_type, int(animal_count) if animal_count else 0,
            int(calves_count) if calves_count else 0, milk_per_day, animal_age,
            breed, pregnancy_status, vaccination_history, previous_issues,
            current_issue, doctor_questions, image_path, emergency_case, "Pending",
            "", ""
        ))
        conn.commit()
        conn.close()

        return render_template(
            "consultation_success.html",
            doctor=nearest_doctor,
            doctor_location=nearest_location,
            distance_km=nearest_distance,
            doctor_map_link=get_google_maps_link(nearest_location["latitude"], nearest_location["longitude"]) if nearest_location else None
        )

    conn = get_db_connection()
    my_consultations = conn.execute("""
        SELECT c.*, p.medicine_name, p.dosage, p.duration, p.instructions, p.prescription_file,
               u.name AS doctor_name, u.phone AS doctor_phone
        FROM consultations c
        LEFT JOIN prescriptions p ON p.consultation_id = c.id
        LEFT JOIN users u ON u.id = c.doctor_id
        WHERE c.farmer_id = ?
        ORDER BY c.id DESC
    """, (session["user_id"],)).fetchall()
    conn.close()

    my_location = get_user_location(session["user_id"])
    my_map_link = get_google_maps_link(my_location["latitude"], my_location["longitude"]) if my_location else None
    nearest_doctor, doctor_location, distance_km, doctor_map_link = get_nearest_doctor(session["user_id"])

    latest_voice_item = None
    if my_consultations:
        first = my_consultations[0]
        last_doctor_update = first["last_doctor_update"] or ""
        farmer_last_voice_played = first["farmer_last_voice_played"] or ""

        if (
            last_doctor_update
            and last_doctor_update != farmer_last_voice_played
            and (first["status"] in ["Consulted", "Treatment Given", "Follow Up Required"])
            and (((first["medicine_name"] or "").strip()) or ((first["instructions"] or "").strip()))
        ):
            latest_voice_item = first

    return render_template(
        "farmer_dashboard.html",
        name=session["name"],
        my_location=my_location,
        my_map_link=my_map_link,
        doctor=nearest_doctor,
        doctor_location=doctor_location,
        distance_km=distance_km,
        doctor_map_link=doctor_map_link,
        consultations=my_consultations,
        latest_voice_item=latest_voice_item
    )


@app.route("/mark_voice_played/<int:consultation_id>", methods=["POST"])
def mark_voice_played(consultation_id):
    if "user_id" not in session or session.get("role") != "Farmer":
        return jsonify({"success": False, "message": "Unauthorized"}), 403

    conn = get_db_connection()
    consultation = conn.execute("""
        SELECT id, farmer_id, last_doctor_update
        FROM consultations
        WHERE id = ? AND farmer_id = ?
    """, (consultation_id, session["user_id"])).fetchone()

    if not consultation:
        conn.close()
        return jsonify({"success": False, "message": "Consultation not found"}), 404

    conn.execute("""
        UPDATE consultations
        SET farmer_last_voice_played = ?
        WHERE id = ?
    """, (consultation["last_doctor_update"] or "", consultation_id))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Voice marked as played"})


@app.route("/doctor_dashboard")
def doctor_dashboard():
    if "user_id" not in session or session.get("role") != "Doctor":
        return redirect(url_for("login"))

    conn = get_db_connection()
    consultations = conn.execute("SELECT * FROM consultations ORDER BY emergency_case DESC, id DESC").fetchall()
    doctor_profile = conn.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    conn.close()

    doctor_location = get_user_location(session["user_id"])
    doctor_map_link = get_google_maps_link(doctor_location["latitude"], doctor_location["longitude"]) if doctor_location else None

    items = []
    for consultation in consultations:
        farmer_location = get_user_location(consultation["farmer_id"])
        distance_km = None
        farmer_map_link = get_google_maps_link(farmer_location["latitude"], farmer_location["longitude"]) if farmer_location else None

        if doctor_location and farmer_location:
            distance_km = calculate_distance(
                doctor_location["latitude"], doctor_location["longitude"],
                farmer_location["latitude"], farmer_location["longitude"]
            )

        conn = get_db_connection()
        prescription = conn.execute("""
            SELECT * FROM prescriptions
            WHERE consultation_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (consultation["id"],)).fetchone()
        conn.close()

        items.append({
            "consultation": consultation,
            "farmer_location": farmer_location,
            "farmer_map_link": farmer_map_link,
            "distance_km": distance_km,
            "prescription": prescription
        })

    return render_template(
        "doctor_dashboard.html",
        name=session["name"],
        doctor_profile=doctor_profile,
        doctor_location=doctor_location,
        doctor_map_link=doctor_map_link,
        items=items
    )


@app.route("/update_consultation/<int:consultation_id>", methods=["POST"])
def update_consultation(consultation_id):
    if "user_id" not in session or session.get("role") != "Doctor":
        return redirect(url_for("login"))

    status = request.form.get("status", "Pending").strip()
    medicine_name = request.form.get("medicine_name", "").strip()
    dosage = request.form.get("dosage", "").strip()
    duration = request.form.get("duration", "").strip()
    instructions = request.form.get("instructions", "").strip()
    follow_up_date = request.form.get("follow_up_date", "").strip()

    prescription_file = ""
    file = request.files.get("prescription_file")

    if file and file.filename:
        if not allowed_file(file.filename, ALLOWED_PRESCRIPTION_EXTENSIONS):
            flash("Invalid prescription file type.")
            return redirect(url_for("doctor_dashboard"))
        filename = secure_filename(file.filename)
        save_path = os.path.join(app.config["PRESCRIPTION_FOLDER"], filename)
        file.save(save_path)
        prescription_file = save_path.replace("\\", "/")

    conn = get_db_connection()

    conn.execute("""
        UPDATE consultations
        SET status = ?, doctor_id = ?, follow_up_date = ?, last_doctor_update = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (status, session["user_id"], follow_up_date, consultation_id))

    existing = conn.execute(
        "SELECT id, prescription_file FROM prescriptions WHERE consultation_id = ? ORDER BY id DESC LIMIT 1",
        (consultation_id,)
    ).fetchone()

    if existing:
        if not prescription_file:
            prescription_file = existing["prescription_file"] or ""
        conn.execute("""
            UPDATE prescriptions
            SET medicine_name = ?, dosage = ?, duration = ?, instructions = ?,
                prescription_file = ?, doctor_id = ?, created_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (
            medicine_name, dosage, duration, instructions,
            prescription_file, session["user_id"], existing["id"]
        ))
    else:
        conn.execute("""
            INSERT INTO prescriptions (
                consultation_id, doctor_id, medicine_name, dosage,
                duration, instructions, prescription_file
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            consultation_id, session["user_id"], medicine_name,
            dosage, duration, instructions, prescription_file
        ))

    conn.commit()
    conn.close()

    flash("Consultation updated successfully.")
    return redirect(url_for("doctor_dashboard"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)