"""
Centralized configuration for the Resume Analyzer ATS system.

All file paths, dataset schema definitions,
feature engineering parameters, and logging settings are defined here
to avoid magic strings scattered throughout the codebase.
"""

import os

# ---------------------------------------------------------------------------
# Directory paths
# ---------------------------------------------------------------------------
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
LOG_DIR: str = os.path.join(BASE_DIR, "logs")
UPLOAD_DIR: str = os.path.join(BASE_DIR, "uploads")

# Ensure directories exist at import time
for _dir in (LOG_DIR, UPLOAD_DIR):
    os.makedirs(_dir, exist_ok=True)

# ---------------------------------------------------------------------------
# File paths
# ---------------------------------------------------------------------------
LOG_FILE: str = os.path.join(LOG_DIR, "analyzer.log")

# ---------------------------------------------------------------------------
# Education encoding (ordinal)
# ---------------------------------------------------------------------------
EDUCATION_LEVELS: dict[str, int] = {
    "high school": 0,
    "associate": 1,
    "bachelors": 2,
    "bachelor's": 2,
    "bachelor": 2,
    "bachelors": 2,
    "b.tech": 2,
    "b.sc": 2,
    "b.e": 2,
    "bca": 2,
    "masters": 3,
    "master's": 3,
    "master": 3,
    "m.tech": 3,
    "m.sc": 3,
    "mba": 3,
    "mca": 3,
    "phd": 4,
    "ph.d": 4,
    "ph.d.": 4,
    "doctorate": 4,
}

# ---------------------------------------------------------------------------
# Skill aliases — maps alternative names to a canonical form
# ---------------------------------------------------------------------------
SKILL_ALIASES: dict[str, str] = {
    "c sharp": "c#",
    "csharp": "c#",
    "c-sharp": "c#",
    "cpp": "c++",
    "c plus plus": "c++",
    "dot net": ".net",
    "dotnet": ".net",
    "asp.net": ".net",
    "golang": "go",
    "js": "javascript",
    "ts": "typescript",
    "reactjs": "react",
    "react.js": "react",
    "node.js": "node",
    "nodejs": "node",
    "vue.js": "vue",
    "vuejs": "vue",
    "angular.js": "angular",
    "angularjs": "angular",
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "tensorflow": "tensorflow",
    "tf": "tensorflow",
    "pytorch": "pytorch",
    "py torch": "pytorch",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "aws": "aws",
    "amazon web services": "aws",
    "gcp": "google cloud",
    "google cloud platform": "google cloud",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "dl": "deep learning",
    "nlp": "natural language processing",
}

# ---------------------------------------------------------------------------
# Flask settings
# ---------------------------------------------------------------------------
FLASK_HOST: str = "0.0.0.0"
FLASK_PORT: int = 5001
FLASK_DEBUG: bool = False

# ---------------------------------------------------------------------------
# Allowed upload extensions
# ---------------------------------------------------------------------------
ALLOWED_EXTENSIONS: set[str] = {"pdf"}

# ---------------------------------------------------------------------------
# Default skills for demo / fallback
# ---------------------------------------------------------------------------
DEFAULT_REQUIRED_SKILLS: list[str] = ["c", "c++", "java", "python", ".net"]

# ---------------------------------------------------------------------------
# Known skills list for extraction from resumes
# ---------------------------------------------------------------------------
KNOWN_SKILLS: list[str] = [
    "python", "java", "javascript", "typescript", "c", "c++", "c#",
    "ruby", "go", "rust", "swift", "kotlin", "php", "perl", "scala",
    "r", "matlab", "dart", "lua", "haskell", "elixir", "clojure",
    "html", "css", "react", "angular", "vue", "svelte", "next.js",
    "node", "express", "django", "flask", "fastapi", "spring",
    "spring boot", ".net", "asp.net", "rails", "laravel",
    "sql", "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
    "sqlite", "oracle", "dynamodb", "cassandra", "firebase",
    "aws", "azure", "google cloud", "docker", "kubernetes",
    "terraform", "ansible", "jenkins", "ci/cd", "git", "github",
    "linux", "unix", "bash", "powershell",
    "machine learning", "deep learning", "natural language processing",
    "nlp", "computer vision", "tensorflow", "pytorch", "keras",
    "scikit-learn", "pandas", "numpy", "scipy", "matplotlib",
    "data science", "data analysis", "data engineering",
    "big data", "spark", "hadoop", "kafka", "airflow",
    "rest api", "graphql", "microservices", "api",
    "agile", "scrum", "jira", "devops",
    "cybersecurity", "ethical hacking", "networking",
    "blockchain", "iot", "embedded systems",
    "figma", "photoshop", "ui/ux", "ux design",
    "tableau", "power bi", "excel", "sas", "spss",
    "selenium", "jest", "pytest", "junit", "testing",
    "xml", "json", "yaml", "regex",
]

# ---------------------------------------------------------------------------
# Known certifications for extraction from resumes
# ---------------------------------------------------------------------------
KNOWN_CERTIFICATIONS: list[str] = [
    "aws certified", "aws cloud practitioner", "aws solutions architect", "aws developer",
    "aws sysops", "aws devops", "aws machine learning",
    "azure certified", "azure fundamentals", "azure administrator",
    "google cloud certified", "google ml", "google professional",
    "certified kubernetes", "cka", "ckad",
    "pmp", "project management professional",
    "scrum master", "csm", "psm",
    "cisco", "ccna", "ccnp", "ccie",
    "comptia", "security+", "network+", "a+",
    "certified ethical hacker", "ceh", "oscp",
    "data science certification", "ibm data science",
    "deep learning specialization",
    "tensorflow developer", "tensorflow certificate",
    "oracle certified", "java certified",
    "microsoft certified", "mcsa", "mcse",
    "salesforce certified", "sap certified",
    "six sigma", "itil", "togaf",
    "cfa", "cpa", "frm",
    "machine learning specialization",
    "full stack", "meta certification",
]
