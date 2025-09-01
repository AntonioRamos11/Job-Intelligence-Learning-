from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Set


@dataclass(frozen=True)
class Skill:
    key: str
    synonyms: Set[str]
    category: str
    level_hint: str | None = None


# Minimal starter catalog; extend as needed
CATALOG: Dict[str, Skill] = {
    "python": Skill(
        key="python",
        synonyms={"py", "python3"},
        category="language",
    ),
    "linux": Skill(
        key="linux",
        synonyms={"gnu/linux"},
        category="os",
    ),
    "bash": Skill(
        key="bash",
        synonyms={"shell", "sh"},
        category="tooling",
    ),
    "pandas": Skill(
        key="pandas",
        synonyms={"pd"},
        category="library",
    ),
    "llm": Skill(
        key="llm",
        synonyms={"large language model", "foundation model", "generative ai"},
        category="ml",
    ),
    "nlp": Skill(
        key="nlp",
        synonyms={"natural language processing"},
        category="ml",
    ),
    "computer-vision": Skill(
        key="computer-vision",
        synonyms={"cv", "computer vision"},
        category="ml",
    ),
    "docker-compose": Skill(
        key="docker-compose",
        synonyms={"compose"},
        category="devops",
    ),
    "terraform": Skill(
        key="terraform",
        synonyms=set(),
        category="devops",
    ),
    "ansible": Skill(
        key="ansible",
        synonyms=set(),
        category="devops",
    ),
    "kafka": Skill(
        key="kafka",
        synonyms=set(),
        category="data",
    ),
    "spark": Skill(
        key="spark",
        synonyms={"pyspark"},
        category="data",
    ),
    "mssql": Skill(
        key="mssql",
        synonyms={"sql server"},
        category="database",
    ),
    "mongodb": Skill(
        key="mongodb",
        synonyms={"mongo"},
        category="database",
    ),
    "graphql": Skill(
        key="graphql",
        synonyms=set(),
        category="api",
    ),
    "rest": Skill(
        key="rest",
        synonyms={"restful"},
        category="api",
    ),
    "go": Skill(
        key="go",
        synonyms={"golang"},
        category="language",
    ),
    "java": Skill(
        key="java",
        synonyms=set(),
        category="language",
    ),
    "csharp": Skill(
        key="csharp",
        synonyms={"c#"},
        category="language",
    ),
    "typescript": Skill(
        key="typescript",
        synonyms={"ts"},
        category="language",
    ),
    "javascript": Skill(
        key="javascript",
        synonyms={"js"},
        category="language",
    ),
    "nextjs": Skill(
        key="nextjs",
        synonyms={"next.js"},
        category="frontend",
    ),
    "tailwind": Skill(
        key="tailwind",
        synonyms={"tailwindcss"},
        category="frontend",
    ),
    "security": Skill(
        key="security",
        synonyms={"infosec", "cybersecurity", "secops"},
        category="security",
    ),
    "siem": Skill(
        key="siem",
        synonyms=set(),
        category="security",
    ),
    "soc": Skill(
        key="soc",
        synonyms={"security operations"},
        category="security",
    ),
    "iam": Skill(
        key="iam",
        synonyms={"identity and access", "identity access management"},
        category="security",
    ),
    "owasp": Skill(
        key="owasp",
        synonyms=set(),
        category="security",
    ),
    "pentest": Skill(
        key="pentest",
        synonyms={"penetration testing", "pentesting"},
        category="security",
    ),
    "forensics": Skill(
        key="forensics",
        synonyms=set(),
        category="security",
    ),
    "threat-intelligence": Skill(
        key="threat-intelligence",
        synonyms={"threat intel"},
        category="security",
    ),
    "numpy": Skill(
        key="numpy",
        synonyms={"np"},
        category="library",
    ),
    "scikit-learn": Skill(
        key="scikit-learn",
        synonyms={"sklearn", "scikit learn"},
        category="ml",
    ),
    "pytorch": Skill(
        key="pytorch",
        synonyms={"torch"},
        category="ml",
    ),
    "tensorflow": Skill(
        key="tensorflow",
        synonyms={"tf"},
        category="ml",
    ),
    "sql": Skill(
        key="sql",
        synonyms={"postgres", "mysql", "mariadb", "sqlite"},
        category="database",
    ),
    "docker": Skill(
        key="docker",
        synonyms=set(),
        category="devops",
    ),
    "kubernetes": Skill(
        key="kubernetes",
        synonyms={"k8s"},
        category="devops",
    ),
    "aws": Skill(
        key="aws",
        synonyms={"amazon web services"},
        category="cloud",
    ),
    "gcp": Skill(
        key="gcp",
        synonyms={"google cloud"},
        category="cloud",
    ),
    "azure": Skill(
        key="azure",
        synonyms={"microsoft azure"},
        category="cloud",
    ),
    "fastapi": Skill(
        key="fastapi",
        synonyms=set(),
        category="backend",
    ),
    "django": Skill(
        key="django",
        synonyms=set(),
        category="backend",
    ),
    "flask": Skill(
        key="flask",
        synonyms=set(),
        category="backend",
    ),
    "react": Skill(
        key="react",
        synonyms={"react.js", "reactjs"},
        category="frontend",
    ),
    "node": Skill(
        key="node",
        synonyms={"nodejs", "node.js"},
        category="backend",
    ),
}


# Simple learning resources per canonical skill key
LEARNING_RESOURCES: Dict[str, List[Dict[str, str]]] = {
    "python": [
        {"title": "Python Tutorial", "url": "https://docs.python.org/3/tutorial/"},
        {"title": "Automate the Boring Stuff", "url": "https://automatetheboringstuff.com/"},
    ],
    "pandas": [
        {"title": "Pandas User Guide", "url": "https://pandas.pydata.org/docs/user_guide/"},
        {"title": "Data Analysis with Pandas (freeCodeCamp)", "url": "https://www.youtube.com/watch?v=vmEHCJofslg"},
    ],
    "numpy": [
        {"title": "NumPy Quickstart", "url": "https://numpy.org/doc/stable/user/absolute_beginners.html"},
    ],
    "scikit-learn": [
        {"title": "sklearn Tutorial", "url": "https://scikit-learn.org/stable/tutorial/index.html"},
    ],
    "pytorch": [
        {"title": "PyTorch Learn", "url": "https://pytorch.org/learn/"},
    ],
    "tensorflow": [
        {"title": "TensorFlow Tutorials", "url": "https://www.tensorflow.org/tutorials"},
    ],
    "sql": [
        {"title": "SQLBolt", "url": "https://sqlbolt.com/"},
    ],
    "docker": [
        {"title": "Docker Getting Started", "url": "https://docs.docker.com/get-started/"},
    ],
    "kubernetes": [
        {"title": "Kubernetes Basics", "url": "https://kubernetes.io/docs/tutorials/kubernetes-basics/"},
    ],
    "aws": [
        {"title": "AWS Skill Builder (free)", "url": "https://explore.skillbuilder.aws/"},
    ],
    "gcp": [
        {"title": "Google Cloud Training", "url": "https://cloud.google.com/training"},
    ],
    "azure": [
        {"title": "Microsoft Learn: Azure", "url": "https://learn.microsoft.com/azure/"},
    ],
    "fastapi": [
        {"title": "FastAPI Tutorial", "url": "https://fastapi.tiangolo.com/tutorial/"},
    ],
    "django": [
        {"title": "Django Tutorial", "url": "https://docs.djangoproject.com/en/stable/intro/"},
    ],
    "flask": [
        {"title": "Flask Tutorial", "url": "https://flask.palletsprojects.com/en/latest/tutorial/"},
    ],
    "react": [
        {"title": "React Docs (Beta) Learn", "url": "https://react.dev/learn"},
    ],
    "node": [
        {"title": "Node.js Docs", "url": "https://nodejs.org/en/learn"},
    ],
}


def normalize_token(token: str) -> str:
    return token.strip().lower()


def to_canonical_skill(token: str) -> str | None:
    t = normalize_token(token)
    for key, skill in CATALOG.items():
        if t == key:
            return key
        if t in skill.synonyms:
            return key
    return None


def resources_for(skill_key: str) -> List[Dict[str, str]]:
    return LEARNING_RESOURCES.get(skill_key, [])
