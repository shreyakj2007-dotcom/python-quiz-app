import os
import json
import base64
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

from google import genai
from google.genai import types

from flask import Flask, jsonify, request, render_template, session, redirect, url_for
from authlib.integrations.flask_client import OAuth
from score import calculate_percentage, get_grade, save_high_score, load_high_scores

# The new client automatically picks up GEMINI_API_KEY from the environment!
client = genai.Client()

app = Flask(__name__)
# Secret key is required for Flask sessions (which we need to keep the user logged in)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "super-secret-quiz-key-12345")

# --- GOOGLE OAUTH SETUP ---
oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=os.environ.get("GOOGLE_CLIENT_ID"),
    client_secret=os.environ.get("GOOGLE_CLIENT_SECRET"),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

# --- ROUTES ---

@app.route("/")
def index():
    return render_template("index.html")

# 1. Login Route
@app.route('/login')
def login():
    redirect_uri = url_for('auth_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

# 2. Callback Route
@app.route('/auth/callback')
def auth_callback():
    token = google.authorize_access_token()
    user_info = token.get('userinfo')
    session['user'] = user_info
    return redirect('/')

# 3. Logout Route
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

# 4. API to check if someone is logged in
@app.route('/api/user')
def api_user():
    user = session.get('user')
    if user:
        return jsonify({"logged_in": True, "name": user.get('name'), "email": user.get('email')})
    else:
        return jsonify({"logged_in": False}), 401


# --- EXISTING QUIZ API ROUTES ---

@app.route("/api/questions")
def api_questions():
    difficulty = request.args.get("difficulty", "easy").lower()
    count = request.args.get("count", 10, type=int)
    
    prompt = f"""
    Generate {count} multiple-choice questions about Python programming at an '{difficulty}' difficulty level.
    Return ONLY a valid JSON array of objects. Do not wrap it in markdown code blocks (no ```json).
    Each object must have exactly this structure:
    {{
        "question": "The question text here?",
        "options": {{"A": "Option 1", "B": "Option 2", "C": "Option 3", "D": "Option 4"}},
        "answer": "A"
    }}
    """
    
    try:
        # Using the ultra-fast next-gen text model
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
            
        questions = json.loads(text.strip())
        return jsonify({"questions": questions})
        
    except Exception as e:
        print("Gemini Error:", e)
        return jsonify({"error": "Failed to generate questions using Gemini. Please try again."}), 500

@app.route("/api/proctor", methods=["POST"])
def api_proctor():
    try:
        data = request.json
        if not data or "image" not in data:
            return jsonify({"error": "No image provided"}), 400
            
        image_b64 = data["image"].split(",")[1]
        image_bytes = base64.b64decode(image_b64)
        
        prompt = """
        You are an AI proctor for an online exam. Analyze this webcam snapshot of the student.
        Look for the following malpractice violations:
        1. Is there more than one person visible in the frame?
        2. Is the person holding, looking at, or using an external device (like a smartphone, tablet, or another screen)?
        3. Is the person clearly looking away from their main screen repeatedly or for an extended time?
        
        If ANY of these violations are present, reply with exactly "YES" followed by a short, 1-sentence reason (e.g., "YES - A second person is visible in the background").
        If the student looks normal, alone, and is looking at the screen, reply with exactly "NO".
        """
        
        # Prepare the image for the new SDK
        image_part = types.Part.from_bytes(data=image_bytes, mime_type='image/jpeg')
        
        # Using the ultra-fast next-gen multimodal model
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[prompt, image_part]
        )
        text = response.text.strip().upper()
        
        if text.startswith("YES"):
            reason = response.text.strip()[5:].strip() 
            if not reason:
                reason = "Suspicious behavior detected by AI Proctor."
            return jsonify({"violation": True, "reason": reason})
        else:
            return jsonify({"violation": False})
            
    except Exception as e:
        print("Proctoring Error:", e)
        return jsonify({"violation": False, "error": str(e)})

@app.route("/api/score", methods=["POST"])
def api_score():
    data = request.json
    player_name = data.get("playerName", "Anonymous")
    correct_count = data.get("correctCount", 0)
    total_questions = data.get("totalQuestions", 0)
    difficulty = data.get("difficulty", "easy")

    percentage = calculate_percentage(correct_count, total_questions)
    grade, remark = get_grade(percentage)

    save_high_score(player_name, correct_count, total_questions, percentage, difficulty)

    return jsonify({
        "percentage": percentage,
        "grade": grade,
        "remark": remark
    })

@app.route("/api/highscores")
def api_highscores():
    scores_raw = load_high_scores()
    parsed_scores = []
    for entry in scores_raw:
        parts = entry.strip().split(" | ")
        if len(parts) == 5:
            parsed_scores.append({
                "timestamp": parts[0],
                "player": parts[1],
                "difficulty": parts[2],
                "score": parts[3],
                "percentage": parts[4]
            })
    
    try:
        parsed_scores.sort(key=lambda x: float(x['percentage'].replace('%', '')), reverse=True)
    except:
        pass
        
    return jsonify({"highscores": parsed_scores[:10]})

if __name__ == "__main__":
    # Get the port from the hosting provider, or default to 5000 for local testing
    port = int(os.environ.get("PORT", 5000))
    # 0.0.0.0 allows the server to be accessed from the outside world
    app.run(host="0.0.0.0", port=port, debug=False)