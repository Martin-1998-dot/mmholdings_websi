from flask import Flask, render_template_string, request, redirect, url_for, session
import sqlite3, os, time
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'supersecretkey'

DB_PATH = 'database.db'
IMAGE_FOLDER = 'static/images'
PDF_FOLDER = 'static/pdfs'
ADMIN_EMAIL = 'sinathimpande32@gmail.com'
DEFAULT_IMAGE = 'sean-pollock-PhYq704ffdA-unsplash.jpg'

# Ensure folders exist
os.makedirs(IMAGE_FOLDER, exist_ok=True)
os.makedirs(PDF_FOLDER, exist_ok=True)

# Initialize DB
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS properties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            price REAL,
            bedrooms INTEGER,
            bathrooms INTEGER,
            image TEXT,
            pdf TEXT DEFAULT '',
            featured INTEGER DEFAULT 0,
            currency TEXT DEFAULT 'USD'
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------------- Templates ----------------

PROPERTIES_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Properties - M&M Holdings</title>
<style>
body {
    font-family: Arial;
    margin:0; padding:0;
    background: url('/static/images/{{ default_image }}') no-repeat center center fixed;
    background-size: cover;
    color:white;
}
nav { background:#007BFF; text-align:center; padding:10px; }
nav a { color:white; margin:0 10px; text-decoration:none; font-weight:bold; }
nav a:hover { text-decoration:underline; }
h1 { text-align:center; padding:20px; }
.property { border:1px solid #ccc; margin:10px auto; max-width:500px; padding:10px; border-radius:5px; background:rgba(0,0,0,0.6); }
.property img { width:100%; max-height:250px; object-fit:cover; border-radius:5px; }
</style>
</head>
<body>
<nav>
    <a href="/">Home</a>
    <a href="/admin/login">Admin</a>
</nav>
<h1>Properties</h1>
{% for prop in properties %}
<div class="property">
    <img src="{{ url_for('static', filename='images/' + prop[5]) }}" alt="{{ prop[1] }}">
    <h3>{{ prop[1] }} - {{ prop[2] }} {{ prop[8] }}</h3>
    <p>Bedrooms: {{ prop[3] }}, Bathrooms: {{ prop[4] }}</p>
    {% if prop[6] %}
    <p><a href="{{ url_for('static', filename='pdfs/' + prop[6]) }}" target="_blank" style="color:yellow;">Download PDF</a></p>
    {% endif %}
    {% if prop[7] %}
    <p><strong>Featured</strong></p>
    {% endif %}
</div>
{% endfor %}
{% if not properties %}
<p style="text-align:center;">No properties yet.</p>
{% endif %}
</body>
</html>
"""

ADMIN_LOGIN_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin Login</title>
<style>
body { font-family: Arial; text-align:center; padding:50px; background:#f0f0f0; }
form { display:inline-block; background:white; padding:20px; border-radius:5px; }
input, button { display:block; width:100%; padding:10px; margin:10px 0; }
button { background:#007BFF; color:white; border:none; cursor:pointer; border-radius:3px; }
button:hover { background:#0056b3; }
</style>
</head>
<body>
<h2>Admin Login</h2>
<form method="POST">
    <input type="email" name="email" placeholder="Email" required>
    <button type="submit">Login</button>
</form>
</body>
</html>
"""

ADMIN_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin - M&M Holdings</title>
<style>
body {
    font-family: Arial, sans-serif;
    margin:0; padding:0;
    background: url('/static/images/{{ default_image }}') no-repeat center center fixed;
    background-size: cover;
    color:white;
}
nav { background:#007BFF; padding:10px; display:flex; justify-content:center; flex-wrap:wrap; }
nav a { color:white; margin:5px 15px; text-decoration:none; font-weight:bold; }
nav a:hover { text-decoration:underline; }
.container { max-width:500px; margin:20px auto; background:rgba(0,0,0,0.6); padding:20px; border-radius:5px; }
h2 { text-align:center; }
form input, form select, form button { display:block; width:100%; padding:10px; margin:10px 0; }
form button { background:#007BFF; color:white; border:none; cursor:pointer; border-radius:3px; }
form button:hover { background:#0056b3; }
.property-list { margin-top:20px; }
.property-item { border:1px solid #ccc; padding:10px; margin-bottom:10px; border-radius:5px; display:flex; gap:10px; background:white; color:black; }
.property-item img { width:80px; height:60px; object-fit:cover; border-radius:3px; }
</style>
</head>
<body>
<nav>
    <a href="/">Home</a>
    <a href="/admin/logout">Logout</a>
</nav>
<div class="container">
    <h2>Add New Property</h2>
    <form method="POST" enctype="multipart/form-data">
        <input type="text" name="title" placeholder="Property Title" value="{{ default_title }}" required>
        <input type="number" step="0.01" name="price" placeholder="Price" required>
        <select name="currency">
            <option value="USD">USD</option>
            <option value="ZAR">ZAR</option>
            <option value="PULA">PULA</option>
            <option value="EUR">EUR</option>
        </select>
        <input type="number" name="bedrooms" placeholder="Bedrooms" required>
        <input type="number" name="bathrooms" placeholder="Bathrooms" required>
        <label>Upload Image:</label>
        <input type="file" name="image" required>
        <label>Upload PDF Brochure:</label>
        <input type="file" name="pdf">
        <label>Featured:</label>
        <input type="checkbox" name="featured">
        <button type="submit">Add Property</button>
    </form>

    <div class="property-list">
        <h3>Existing Properties</h3>
        {% for prop in properties %}
        <div class="property-item">
            <img src="{{ url_for('static', filename='images/' + prop[5]) }}" alt="{{ prop[1] }}">
            <div>
                <p>{{ prop[1] }} - {{ prop[2] }} {{ prop[8] }}</p>
                <p>Bedrooms: {{ prop[3] }}, Bathrooms: {{ prop[4] }}</p>
            </div>
        </div>
        {% endfor %}
        {% if not properties %}
        <p>No properties yet.</p>
        {% endif %}
    </div>
</div>
</body>
</html>
"""

# ---------------- Routes ----------------

@app.route('/')
def home():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM properties ORDER BY featured DESC, id DESC")
    properties = c.fetchall()
    conn.close()
    return render_template_string(PROPERTIES_HTML, properties=properties, default_image=DEFAULT_IMAGE)

@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email')
        if email == ADMIN_EMAIL:
            session['admin'] = True
            return redirect(url_for('admin'))
        else:
            return "Unauthorized", 401
    return render_template_string(ADMIN_LOGIN_HTML)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('home'))

@app.route('/admin', methods=['GET','POST'])
def admin():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Next property number
    c.execute("SELECT id FROM properties ORDER BY id DESC LIMIT 1")
    last = c.fetchone()
    next_number = last[0] + 1 if last else 1
    default_title = f"Property {next_number}"

    if request.method == 'POST':
        title = request.form.get('title')
        price = float(request.form.get('price'))
        currency = request.form.get('currency')
        bedrooms = int(request.form.get('bedrooms'))
        bathrooms = int(request.form.get('bathrooms'))
        featured = 1 if request.form.get('featured') else 0

        # Image
        file_image = request.files.get('image')
        if file_image:
            filename_img = f"{int(time.time())}_{secure_filename(file_image.filename)}"
            file_image.save(os.path.join(IMAGE_FOLDER, filename_img))
        else:
            filename_img = DEFAULT_IMAGE

        # PDF
        file_pdf = request.files.get('pdf')
        filename_pdf = ''
        if file_pdf and file_pdf.filename:
            filename_pdf = f"{int(time.time())}_{secure_filename(file_pdf.filename)}"
            file_pdf.save(os.path.join(PDF_FOLDER, filename_pdf))

        # Insert property
        c.execute("INSERT INTO properties (title, price, bedrooms, bathrooms, image, pdf, featured, currency) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                  (title, price, bedrooms, bathrooms, filename_img, filename_pdf, featured, currency))
        conn.commit()

    c.execute("SELECT * FROM properties ORDER BY featured DESC, id DESC")
    properties = c.fetchall()
    conn.close()

    return render_template_string(ADMIN_HTML, properties=properties, default_image=DEFAULT_IMAGE, default_title=default_title)

if __name__ == "__main__":
    app.run(debug=True)

