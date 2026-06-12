import random
import uuid
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# Dataset of 50 US States and their Capitals
STATES_CAPITALS = {
    'Alabama': 'Montgomery', 'Alaska': 'Juneau', 'Arizona': 'Phoenix', 'Arkansas': 'Little Rock',
    'California': 'Sacramento', 'Colorado': 'Denver', 'Connecticut': 'Hartford', 'Delaware': 'Dover',
    'Florida': 'Tallahassee', 'Georgia': 'Atlanta', 'Hawaii': 'Honolulu', 'Idaho': 'Boise',
    'Illinois': 'Springfield', 'Indiana': 'Indianapolis', 'Iowa': 'Des Moines', 'Kansas': 'Topeka',
    'Kentucky': 'Frankfort', 'Louisiana': 'Baton Rouge', 'Maine': 'Augusta', 'Maryland': 'Annapolis',
    'Massachusetts': 'Boston', 'Michigan': 'Lansing', 'Minnesota': 'St. Paul', 'Mississippi': 'Jackson',
    'Missouri': 'Jefferson City', 'Montana': 'Helena', 'Nebraska': 'Lincoln', 'Nevada': 'Carson City',
    'New Hampshire': 'Concord', 'New Jersey': 'Trenton', 'New Mexico': 'Santa Fe', 'New York': 'Albany',
    'North Carolina': 'Raleigh', 'North Dakota': 'Bismarck', 'Ohio': 'Columbus', 'Oklahoma': 'Oklahoma City',
    'Oregon': 'Salem', 'Pennsylvania': 'Harrisburg', 'Rhode Island': 'Providence', 'South Carolina': 'Columbia',
    'South Dakota': 'Pierre', 'Tennessee': 'Nashville', 'Texas': 'Austin', 'Utah': 'Salt Lake City',
    'Vermont': 'Montpelier', 'Virginia': 'Richmond', 'Washington': 'Olympia', 'West Virginia': 'Charleston',
    'Wisconsin': 'Madison', 'Wyoming': 'Cheyenne'
}

ALL_CAPITALS = list(STATES_CAPITALS.values())

# In-memory storage for simplicity
# quizzes maps quiz_id -> list of question dicts
# Each question dict: {'state': str, 'options': [str, str, str, str], 'correct': str}
quizzes = {}

# results is a list of dicts: {'student_name': str, 'score': int, 'total': int, 'quiz_id': str}
results = []


@app.route('/')
def faculty_dashboard():
    return render_template('faculty.html')

@app.route('/student')
def student_dashboard():
    return render_template('student.html')


@app.route('/api/generate', methods=['POST'])
def generate_quiz():
    data = request.json
    num_questions = data.get('num_questions', 50)
    num_questions = min(num_questions, 50)
    
    # Generate unique ID
    quiz_id = str(uuid.uuid4())[:8].upper()
    
    # Pick random states
    states = list(STATES_CAPITALS.keys())
    random.shuffle(states)
    selected_states = states[:num_questions]
    
    questions = []
    for state in selected_states:
        correct_capital = STATES_CAPITALS[state]
        # Pick 3 wrong capitals
        wrong_capitals = random.sample([c for c in ALL_CAPITALS if c != correct_capital], 3)
        options = [correct_capital] + wrong_capitals
        random.shuffle(options)
        
        questions.append({
            'state': state,
            'options': options,
            'correct': correct_capital
        })
        
    quizzes[quiz_id] = questions
    
    answer_key = [{"state": q["state"], "correct": q["correct"]} for q in questions]
    
    return jsonify({"quiz_id": quiz_id, "num_questions": num_questions, "answer_key": answer_key})


@app.route('/api/quiz/<quiz_id>', methods=['GET'])
def get_quiz(quiz_id):
    if quiz_id not in quizzes:
        return jsonify({"error": "Quiz not found"}), 404
        
    questions = quizzes[quiz_id]
    # Strip correct answers before sending to client
    client_questions = [{"state": q["state"], "options": q["options"]} for q in questions]
    
    return jsonify({"quiz_id": quiz_id, "questions": client_questions})


@app.route('/api/submit', methods=['POST'])
def submit_quiz():
    data = request.json
    quiz_id = data.get('quiz_id')
    student_name = data.get('student_name')
    answers = data.get('answers', [])
    
    if quiz_id not in quizzes:
        return jsonify({"error": "Quiz not found"}), 404
        
    original_questions = {q['state']: q['correct'] for q in quizzes[quiz_id]}
    
    score = 0
    total = len(original_questions)
    
    for ans in answers:
        state = ans.get('state')
        provided_answer = ans.get('answer')
        
        if state in original_questions and provided_answer == original_questions[state]:
            score += 1
            
    # Save result
    results.append({
        "quiz_id": quiz_id,
        "student_name": student_name,
        "score": score,
        "total": total
    })
    
    return jsonify({"score": score, "total": total})


@app.route('/api/results', methods=['GET'])
def get_results():
    # Return results (latest first)
    return jsonify({"results": results[::-1]})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
