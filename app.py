import os, uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "private_uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-for-any-shared-demo")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "citysignal.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
db = SQLAlchemy(app)

ALLOWED = {"png", "jpg", "jpeg", "webp"}
CATEGORIES = ["Infrastructure", "Environment", "Education", "Public necessities",
              "Community welfare", "Public spaces", "Other"]

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    category = db.Column(db.String(60), nullable=False)
    description = db.Column(db.Text, nullable=False)
    locality = db.Column(db.String(120), nullable=False)
    image_name = db.Column(db.String(240))
    image_screening = db.Column(db.String(100), default="Not screened")
    status = db.Column(db.String(40), default="Pending review")
    support_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

def allowed_file(name):
    return "." in name and name.rsplit(".", 1)[1].lower() in ALLOWED

def screen_image(filename):
    # Prototype-only screening: checks file type and basic image readability.
    # This is NOT an AI detector and cannot establish authenticity or location.
    try:
        from PIL import Image
        path = os.path.join(UPLOAD_DIR, filename)
        with Image.open(path) as im:
            im.verify()
        return "Readable image · manual review required"
    except Exception:
        return "Could not validate image · manual review required"

@app.route("/")
def index():
    category = request.args.get("category", "All")
    query = request.args.get("q", "").strip()
    reports = Report.query.filter_by(status="Approved").order_by(Report.created_at.desc())
    if category != "All":
        reports = reports.filter_by(category=category)
    if query:
        reports = reports.filter(Report.title.ilike(f"%{query}%") |
                                 Report.locality.ilike(f"%{query}%"))
    return render_template("index.html", reports=reports.all(),
                           categories=CATEGORIES, selected=category, query=query)

@app.route("/report", methods=["GET", "POST"])
def report():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "")
        description = request.form.get("description", "").strip()
        locality = request.form.get("locality", "").strip()
        image = request.files.get("image")
        if not all([title, category, description, locality]):
            flash("Please complete all required fields.", "error")
            return redirect(url_for("report"))
        if category not in CATEGORIES:
            abort(400)
        image_name = None
        screening = "No image submitted"
        if image and image.filename:
            if not allowed_file(image.filename):
                flash("Upload JPG, PNG or WEBP images only.", "error")
                return redirect(url_for("report"))
            ext = secure_filename(image.filename).rsplit(".", 1)[1].lower()
            image_name = f"{uuid.uuid4().hex}.{ext}"
            image.save(os.path.join(UPLOAD_DIR, image_name))
            screening = screen_image(image_name)
        item = Report(title=title, category=category, description=description,
                      locality=locality, image_name=image_name,
                      image_screening=screening, status="Pending review")
        db.session.add(item)
        db.session.commit()
        flash("Request submitted. It will appear publicly only after moderator approval.", "success")
        return redirect(url_for("thanks", report_id=item.id))
    return render_template("report.html", categories=CATEGORIES)

@app.route("/thanks/<int:report_id>")
def thanks(report_id):
    item = Report.query.get_or_404(report_id)
    return render_template("thanks.html", item=item)

@app.route("/support/<int:report_id>", methods=["POST"])
def support(report_id):
    item = Report.query.get_or_404(report_id)
    if item.status == "Approved":
        item.support_count += 1
        db.session.commit()
        flash("Your support was recorded.", "success")
    return redirect(url_for("index"))

@app.route("/moderator")
def moderator():
    # Demo-only moderator page. Add authentication before any deployment.
    items = Report.query.filter(Report.status != "Approved").order_by(Report.created_at.desc()).all()
    return render_template("moderator.html", reports=items)

@app.route("/moderate/<int:report_id>/<decision>", methods=["POST"])
def moderate(report_id, decision):
    # Demo-only action; no authentication in this learning prototype.
    item = Report.query.get_or_404(report_id)
    if decision == "approve":
        item.status = "Approved"
    elif decision == "reject":
        item.status = "Rejected"
    else:
        abort(400)
    db.session.commit()
    flash(f"Request {item.status.lower()}.", "success")
    return redirect(url_for("moderator"))

@app.route("/private-image/<filename>")
def private_image(filename):
    # Prototype note: private evidence is not linked from public feed.
    # Production must enforce requester/moderator/organisation permissions here.
    return send_from_directory(UPLOAD_DIR, filename)

@app.route("/health")
def health():
    return {"status": "ok", "prototype": True}

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
