from flask import Flask, render_template, request
from pypdf import PdfReader
from docx import Document
from io import BytesIO
import nltk
import re
from nltk.tokenize import wordpunct_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

app = Flask(__name__)


def extract_text(file):
    filename = file.filename.lower()
    content = file.read()

    if filename.endswith(".pdf"):
        reader = PdfReader(BytesIO(content))
        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text

    elif filename.endswith(".docx"):
        document = Document(BytesIO(content))
        text = ""

        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

        return text

    elif filename.endswith(".txt"):
        return content.decode("utf-8", errors="ignore")

    else:
        raise ValueError("Unsupported file format")

def preprocess_text(text):
    tokens = wordpunct_tokenize(text.lower())

    stop_words = set(stopwords.words("english"))
    lemmatizer = WordNetLemmatizer()

    filtered_words = []

    for word in tokens:
        if word.isalpha() and word not in stop_words:
            filtered_words.append(lemmatizer.lemmatize(word))

    return filtered_words

SKILLS = [
    "python", "java", "c", "c++", "javascript", "js",
    "html", "css", "flask", "django", "react",
    "sql", "mysql", "mongodb", "opencv",
    "machine learning", "deep learning",
    "artificial intelligence", "generative ai",
    "nlp", "data science", "data analysis",
    "pandas", "numpy", "scikit-learn",
    "tensorflow", "pytorch", "git", "github",
    "android studio", "api", "cloud computing"
]


def extract_skills(text):
    text = text.lower()
    detected_skills = []

    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text):
            detected_skills.append(skill)
    if "js" in detected_skills:
        if "javascript" not in detected_skills:
            detected_skills.append("javascript")
    return detected_skills

JOB_ROLES = {
    "Python Developer Intern": [
        "python", "flask", "sql", "git"
    ],
    "Java Developer Intern": [
        "java", "sql", "mysql", "git"
    ],
    "Web Developer Intern": [
        "html", "css", "javascript", "react", "api"
    ],
    "Machine Learning Intern": [
        "python", "machine learning", "numpy",
        "pandas", "scikit-learn"
    ],
    "AI Developer Intern": [
        "python", "generative ai", "machine learning",
        "opencv"
    ],
    "Android Developer Intern": [
        "java", "android studio", "api"
    ],
    "Data Analyst Intern": [
        "python", "sql", "mysql", "pandas", "numpy"
    ]
}


def recommend_jobs(detected_skills):
    recommendations = []

    for role, required_skills in JOB_ROLES.items():
        matched = [
            skill for skill in required_skills
            if skill in detected_skills
        ]

        missing = [
            skill for skill in required_skills
            if skill not in detected_skills
        ]

        score = round(
            len(matched) / len(required_skills) * 100
        )

        recommendations.append({
            "role": role,
            "score": score,
            "matched": matched,
            "missing": missing
        })

    recommendations.sort(
        key=lambda job: job["score"],
        reverse=True
    )

    return recommendations

def generate_suggestions(job_recommendations):
    suggestions = []

    for job in job_recommendations:
        if job["missing"]:
            suggestions.append(
                "For " + job["role"] +
                ", consider learning: " +
                ", ".join(job["missing"])
            )

    if not suggestions:
        suggestions.append(
            "Your resume matches the skills of the top recommended roles."
        )

    return suggestions

@app.route("/", methods=["GET", "POST"])
def home():
    extracted_text = None
    processed_words = None
    detected_skills = None
    job_recommendations = None
    suggestions = None
    total_skills = 0
    best_job = None
    highest_score = 0
    error = None

    if request.method == "POST":
        file = request.files.get("resume")

        if file and file.filename:
            try:
                extracted_text = extract_text(file)
                processed_words = preprocess_text(extracted_text)
                detected_skills = extract_skills(extracted_text)
                job_recommendations = recommend_jobs(detected_skills)
                total_skills = len(detected_skills)

                if job_recommendations:
                   best_job = job_recommendations[0]["role"]
                   highest_score = job_recommendations[0]["score"]
                suggestions = generate_suggestions(job_recommendations)
                print("NLTK OUTPUT:", processed_words[:20])

                if not extracted_text.strip():
                    error = "No readable text found in the resume."

            except Exception as e:
                error = str(e)
        else:
            error = "Please upload a resume."

    return render_template(
    "index.html",
    extracted_text=extracted_text,
    processed_words=processed_words,
    detected_skills=detected_skills,
    job_recommendations=job_recommendations,
    suggestions=suggestions,
    total_skills=total_skills,
    best_job=best_job,
    highest_score=highest_score,
    error=error
)

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)