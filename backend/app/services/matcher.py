import re
SKILL_BANK = {"python","java","javascript","typescript","react","node.js","fastapi","django","flask","sql","postgresql","mysql","mongodb","html","css","git","docker","aws","machine learning","nlp","data analysis","pandas","numpy","rest api","communication","c","c++","linux","excel","power bi"}

def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower())

def extract_skills(text: str) -> list[str]:
    normalized = normalize(text)
    return sorted(skill for skill in SKILL_BANK if re.search(r"(?<![\w+#])" + re.escape(skill) + r"(?![\w+#])", normalized))

def calculate_match(resume_text: str, job_description: str, required_skills: str):
    candidate = set(extract_skills(resume_text))
    required = set(extract_skills(required_skills + " " + job_description))
    matched, missing = sorted(candidate & required), sorted(required - candidate)
    score = round(len(matched) / len(required) * 100, 2) if required else 0.0
    return score, matched, missing
