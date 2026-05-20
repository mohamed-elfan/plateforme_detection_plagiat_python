import os
import shutil
from datetime import datetime

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from .plagiarism import allowed_file, analyze_against_database

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    submissions = sorted(os.listdir(current_app.config["SUBMISSION_FOLDER"]))
    return render_template("index.html", submissions=submissions)


@bp.route("/submit", methods=["GET", "POST"])
def submit():
    if request.method == "POST":
        file = request.files.get("file")
        if not file or file.filename == "":
            flash("Veuillez choisir un fichier.", "error")
            return redirect(request.url)
        if not allowed_file(file.filename):
            flash("Formats acceptes: TXT, PDF, DOCX.", "error")
            return redirect(request.url)

        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        final_name = f"{timestamp}_{filename}"
        path = os.path.join(current_app.config["SUBMISSION_FOLDER"], final_name)
        file.save(path)
        flash("Travail ajoute avec succes.", "success")
        return redirect(url_for("main.index"))
    return render_template("submit.html")


@bp.route("/check", methods=["GET", "POST"])
def check():
    results = None
    checked_filename = None
    if request.method == "POST":
        file = request.files.get("file")
        if not file or file.filename == "":
            flash("Veuillez choisir un fichier.", "error")
            return redirect(request.url)
        if not allowed_file(file.filename):
            flash("Formats acceptes: TXT, PDF, DOCX.", "error")
            return redirect(request.url)

        filename = secure_filename(file.filename)
        checked_filename = filename
        temp_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        file.save(temp_path)
        results = analyze_against_database(temp_path, current_app.config["SUBMISSION_FOLDER"])
    return render_template("check.html", results=results, checked_filename=checked_filename)


@bp.route("/delete/<path:filename>", methods=["POST"])
def delete_submission(filename):
    safe_name = secure_filename(filename)
    path = os.path.join(current_app.config["SUBMISSION_FOLDER"], safe_name)
    if os.path.exists(path):
        os.remove(path)
        flash("Fichier supprime.", "success")
    return redirect(url_for("main.index"))
