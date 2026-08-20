from flask import Flask, render_template, request, send_file
from pypdf import PdfReader
import re

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    file = request.files.get("resume")

    if not file or file.filename == "":
        return "Please upload a PDF"

    if not file.filename.lower().endswith(".pdf"):
        return "PDF files only"

    file.save("resume.pdf")

    pdf = PdfReader("resume.pdf")

    text = ""

    for page in pdf.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    # EMAIL
    email_match = re.search(r'\S+@\S+\.\S+', text)
    email = email_match.group() if email_match else "Not found"

    # PHONE
    phone_match = re.search(
        r'(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}',
        text
    )
    phone = phone_match.group() if phone_match else "Not found"

    # NAME
    name = "Not found"

    for line in text.split("\n"):

        line = line.strip()

        if not line:
            continue

        if "@" in line:
            continue

        if re.search(r'\d', line):
            continue

        if len(line.split()) <= 5:
            name = line
            break

    # LOCATION
    location_match = re.search(
        r'(?:Location|Address|City)\s*[:\-]?\s*([A-Za-z ]+)',
        text,
        re.IGNORECASE
    )

    location = (
        location_match.group(1).strip()
        if location_match
        else "Not found"
    )

    # SECTION FUNCTION
    def get_section(title, next_titles):

        lower_text = text.lower()

        start = lower_text.find(title.lower())

        if start == -1:
            return "Not found"

        data = text[start + len(title):]

        positions = []

        for next_title in next_titles:

            pos = data.lower().find(next_title.lower())

            if pos != -1:
                positions.append(pos)

        if positions:
            data = data[:min(positions)]

        data = data.strip()

        return data if data else "Not found"

    next_sections = [
        "EDUCATION",
        "SKILLS",
        "TECHNICAL SKILLS",
        "PROJECTS",
        "PROJECT",
        "INTERNSHIP",
        "INTERNSHIPS",
        "WORK EXPERIENCE",
        "CERTIFICATIONS",
        "CERTIFICATION",
        "CERTIFICATES"
    ]

    # EDUCATION
    education = get_section(
        "EDUCATION",
        [
            "SKILLS",
            "TECHNICAL SKILLS",
            "PROJECTS",
            "PROJECT",
            "INTERNSHIP",
            "INTERNSHIPS",
            "CERTIFICATIONS",
            "CERTIFICATION"
        ]
    )

    # SKILLS
    skills = get_section(
        "SKILLS",
        [
            "EDUCATION",
            "PROJECTS",
            "PROJECT",
            "INTERNSHIP",
            "INTERNSHIPS",
            "CERTIFICATIONS",
            "CERTIFICATION"
        ]
    )

    # PROJECTS
    projects = get_section(
        "PROJECTS",
        [
            "EDUCATION",
            "SKILLS",
            "INTERNSHIP",
            "INTERNSHIPS",
            "CERTIFICATIONS",
            "CERTIFICATION"
        ]
    )

    # INTERNSHIP
    internship = get_section(
        "INTERNSHIP",
        [
            "EDUCATION",
            "SKILLS",
            "PROJECTS",
            "CERTIFICATIONS",
            "CERTIFICATION"
        ]
    )

    # CERTIFICATIONS
    certifications = get_section(
        "CERTIFICATIONS",
        [
            "EDUCATION",
            "SKILLS",
            "PROJECTS",
            "INTERNSHIP"
        ]
    )

    # MISSING
    missing = []

    fields = {
        "Name": name,
        "Email": email,
        "Phone": phone,
        "Location": location,
        "Education": education,
        "Skills": skills,
        "Projects": projects,
        "Internship": internship,
        "Certifications": certifications
    }

    for field, value in fields.items():

        if value == "Not found":
            missing.append(field)

    # SCORE
    score = 0

    if name != "Not found":
        score += 10

    if email != "Not found":
        score += 10

    if phone != "Not found":
        score += 10

    if location != "Not found":
        score += 10

    if education != "Not found":
        score += 15

    if skills != "Not found":
        score += 15

    if projects != "Not found":
        score += 15

    if internship != "Not found":
        score += 5

    if certifications != "Not found":
        score += 10

    # SUGGESTIONS
    suggestions = []

    for item in missing:
        suggestions.append(
            "Add your " + item + " section."
        )

    # SAVE FOR DOWNLOAD
    app.config["data"] = fields
    app.config["score"] = score

    return render_template(
        "result.html",
        name=name,
        email=email,
        phone=phone,
        location=location,
        education=education,
        skills=skills,
        projects=projects,
        internship=internship,
        certifications=certifications,
        missing=missing,
        suggestions=suggestions,
        score=score
    )


@app.route("/download")
def download():

    data = app.config.get("data")

    if not data:
        return "Upload resume first"

    score = app.config.get("score", 0)

    result = f"""
RESUME PARSER RESULT
====================

Name: {data["Name"]}
Email: {data["Email"]}
Phone: {data["Phone"]}
Location: {data["Location"]}

EDUCATION
{data["Education"]}

SKILLS
{data["Skills"]}

PROJECTS
{data["Projects"]}

INTERNSHIP
{data["Internship"]}

CERTIFICATIONS
{data["Certifications"]}

RESUME SCORE: {score}/100
"""

    with open(
        "Resume_Result.txt",
        "w",
        encoding="utf-8"
    ) as f:
        f.write(result)

    return send_file(
        "Resume_Result.txt",
        as_attachment=True,
        download_name="Resume_Result.txt"
    )


if __name__ == "__main__":
    app.run(debug=True)