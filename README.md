# 🐍 Python Quiz Application — Mini Project
A console-based **Quiz Application** built with Python, designed as a mini project for first-year Engineering / Polytechnic students.
---
## 📁 Project Structure
```
quiz-application/
│
├── main.py          # Program entry point (main menu & flow control)
├── questions.py     # Question database (Easy / Medium / Hard)
├── quiz.py          # Core quiz logic (display, input, timer, shuffle)
├── score.py         # Score calculation & high-score file storage
├── high_scores.txt  # Auto-generated leaderboard file
└── README.md        # This file
```
---
## ✨ Features
|
 Feature                  
|
 Description                                          
|
|
--------------------------
|
------------------------------------------------------
|
|
 Multiple-choice questions
|
 4 options (A, B, C, D) per question                  
|
|
 3 Difficulty levels      
|
 Easy 🟢, Medium 🟡, Hard 🔴                         
|
|
 Randomized questions     
|
 Questions are shuffled every time                    
|
|
 Optional timer           
|
 15s or 30s countdown per question                    
|
|
 Score & percentage       
|
 Calculated and displayed at the end                  
|
|
 Grade & remark           
|
 A+ through F with motivational messages              
|
|
 High score leaderboard   
|
 Scores saved to 
`high_scores.txt`
|
|
 Configurable count       
|
 Choose how many questions to attempt                 
|
---
## 🚀 How to Run
```bash
# Navigate to the project folder
cd quiz-application
# Run the application
python main.py
```
> **Requires:** Python 3.6 or above (no external libraries needed).
---
## 🖥️ Sample Output
```
=======================================================
  ╔═══════════════════════════════════════════════╗
  ║                                               ║
  ║      🐍  PYTHON QUIZ APPLICATION  🐍         ║
  ║                                               ║
  ║   Test your Python knowledge with fun         ║
  ║   multiple-choice questions!                  ║
  ║                                               ║
  ╚═══════════════════════════════════════════════╝
=======================================================
  👤 Enter your name: Shreya
  👋 Welcome, Shreya! Let's test your Python skills!
───────────────────────────────────────────────────────
  📋 MAIN MENU
───────────────────────────────────────────────────────
    1. 🎮 Start Quiz
    2. 🏆 View High Scores
    3. 🚪 Exit
───────────────────────────────────────────────────────
  Enter your choice (1/2/3): 1
=======================================================
  📊 SELECT DIFFICULTY LEVEL
=======================================================
    1. 🟢 Easy   — Basics of Python
    2. 🟡 Medium — Intermediate concepts
    3. 🔴 Hard   — Advanced Python topics
=======================================================
  Enter your choice (1/2/3): 1
  ✅ You selected: EASY mode
=======================================================
  ⏱️  TIMER SETTINGS
=======================================================
    1. ❌ No timer (take your time)
    2. ⏳ 15 seconds per question
    3. ⏳ 30 seconds per question
=======================================================
  Enter your choice (1/2/3): 1
  ✅ Timer disabled — no rush!
  📦 10 questions available in this category.
  How many questions would you like? (1–10, or 'all'): 3
🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀
  LET'S BEGIN THE QUIZ!
🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀
───────────────────────────────────────────────────────
  📝 Question 1 of 3
───────────────────────────────────────────────────────
  What is the output of print(2 ** 3)?
    A. 6
    B. 8
    C. 9
    D. 5
  👉 Your answer (A/B/C/D): B
  ✅ Correct! Well done! 🎯
───────────────────────────────────────────────────────
  📝 Question 2 of 3
───────────────────────────────────────────────────────
  Which keyword is used to define a function in Python?
    A. func
    B. define
    C. def
    D. function
  👉 Your answer (A/B/C/D): C
  ✅ Correct! Well done! 🎯
───────────────────────────────────────────────────────
  📝 Question 3 of 3
───────────────────────────────────────────────────────
  What does the len() function do?
    A. Returns the largest item
    B. Returns the length of an object
    C. Returns the smallest item
    D. Converts to a list
  👉 Your answer (A/B/C/D): A
  ❌ Wrong! The correct answer was: B. Returns the length of an object
=======================================================
  📊 QUIZ RESULTS
=======================================================
    👤 Player       : Shreya
    📚 Difficulty   : EASY
    ✅ Correct      : 2 / 3
    📈 Percentage   : 66.7%
    🏅 Grade        : C
    💬 Remark       : Good effort! A little more practice will help! 💪
=======================================================
  💾 Score saved to high scores!
```
---
## 🧠 Concepts Used
This project demonstrates the following Python concepts:
- **Functions** — modular code with `def` and parameters
- **Loops** — `while` and `for` loops for menu and quiz flow
- **Conditional Statements** — `if/elif/else` for validation and grading
- **Lists** — storing collections of question dictionaries
- **Dictionaries** — structuring question data with key-value pairs
- **String Formatting** — f-strings for clean output
- **File Handling** — reading/writing high scores with `open()`
- **Modules/Imports** — splitting code across multiple `.py` files
- **Random Module** — shuffling questions with `random.shuffle()`
- **Threading** — optional timer using `threading.Timer`
- **Exception Handling** — `try/except` for robust input
---
## 📄 License
This project is created for educational purposes. Free to use and modify.