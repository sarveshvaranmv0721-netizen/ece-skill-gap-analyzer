from flask import Flask, request, jsonify
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

# Load domain data
with open('domains.json') as f:
    data = json.load(f)

# Classification function (expects percentage)
def classify(score):
    if score >= 70:
        return "Strong"
    elif score >= 40:
        return "Moderate"
    else:
        return "Weak"

# Final level logic
def overall_level(concept, logic, practical):
    if "Weak" in [concept, logic, practical]:
        return "Beginner"
    elif "Moderate" in [concept, logic, practical]:
        return "Intermediate"
    else:
        return "Advanced"

@app.route('/')
def home():
    return "Backend Running"

@app.route('/analyze', methods=['POST'])
def analyze():
    req = request.json
    domain = req['domain']
    answers = req['answers']

    questions = data[domain]['questions']

    concept_score = 0
    logic_score = 0
    practical_score = 0

    concept_total = 0
    logic_total = 0
    practical_total = 0

    # Evaluate answers
    for i, q in enumerate(questions):
        if q['type'] == "concept":
            concept_total += 10
            if answers[i] == q['answer']:
                concept_score += 10

        elif q['type'] == "logic":
            logic_total += 10
            if answers[i] == q['answer']:
                logic_score += 10

        elif q['type'] == "practical":
            practical_total += 10
            if answers[i] == q['answer']:
                practical_score += 10

    # Convert to percentage (IMPORTANT FIX)
    concept_percent = (concept_score / concept_total) * 100 if concept_total else 0
    logic_percent = (logic_score / logic_total) * 100 if logic_total else 0
    practical_percent = (practical_score / practical_total) * 100 if practical_total else 0

    # Classification
    concept_level = classify(concept_percent)
    logic_level = classify(logic_percent)
    practical_level = classify(practical_percent)

    # Final level
    final_level = overall_level(concept_level, logic_level, practical_level)

    # Weak area detection
    skills = data[domain]['skills']
    levels = [concept_level, logic_level, practical_level]

    weak_areas = []
    for i in range(len(levels)):
        if levels[i] == "Weak":
            weak_areas.append(skills[i])

    return jsonify({
        "concept": concept_level,
        "logic": logic_level,
        "practical": practical_level,
        "final_level": final_level,
        "weak_areas": weak_areas,
        "analysis": {
            "reason": "Performance evaluated across concept, logic, and practical sections",
            "suggestion": "Focus more on weak areas with hands-on practice"
        }
    })

@app.route('/recommend', methods=['POST'])
def recommend():
    domain = request.json['domain']

    return jsonify({
        "resources": data[domain]['resources']
    })

@app.route('/tasks', methods=['POST'])
def tasks():
    domain = request.json['domain']
    level = request.json['level']

    return jsonify({
        "tasks": data[domain]['tasks'][level]
    })

if __name__ == '__main__':
    app.run(debug=True)