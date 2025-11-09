import os
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, abort, render_template_string
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "xxxxxxxxxxxxxxxxxxxxxxx"

ADMIN_USER = "xxxxxxxxxxxxxxx"
ADMIN_PASS = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# Upload folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'upload')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ----------------------------
# Routes
# ----------------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash("No file selected.", "error")
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash("No file selected.", "error")
            return redirect(request.url)

        # Use secure_filename to avoid directory traversal
        filename = secure_filename(file.filename)
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(save_path)
        flash(f"Uploaded: {filename}", "success")
        return redirect(url_for('upload'))

    return render_template('upload.html')


@app.route("/show", methods=("GET", "POST"))
def show():
    try:
        files = sorted(os.listdir(UPLOAD_FOLDER))
    except Exception:
        files = []

    stats = {}
    for fn in files:
        try:
            stats[fn] = f"{os.path.getsize(os.path.join(UPLOAD_FOLDER, fn))} bytes"
        except Exception:
            stats[fn] = ""

    search_result = None
    if request.method == "POST":
        q = request.form.get("q", "").strip()

        exists = os.path.exists(os.path.join(UPLOAD_FOLDER, q))
        basic_msg = f"File: {q} Exists: {exists} "
        templator = "Search result: " + q

        try:
            rendered = render_template_string(templator)
            search_result = basic_msg + rendered
        except Exception as e:
            search_result = basic_msg + f"ERROR rendering template: {e}"

    return render_template("show.html", files=files, stats=stats, search_result=search_result)


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    filename = secure_filename(filename)
    try:
        return send_from_directory(UPLOAD_FOLDER, filename)
    except FileNotFoundError:
        abort(404)


@app.route('/admin', methods=['GET', 'POST'])
def admin():
    message = None

    if request.method == 'POST':
        user = request.form.get('username', '')
        pw = request.form.get('password', '')

        if user == ADMIN_USER and pw == ADMIN_PASS:
            return render_template('admin_panel.html', username=user)
        else:
            message = "Invalid username or password."

    return render_template('admin_login.html', message=message)


# ----------------------------
# Run app
# ----------------------------
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8080, debug=False)
