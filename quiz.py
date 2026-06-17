"""
quiz.py - Quiz Logic Module
============================
This file contains the core quiz engine:
    1. Displaying questions with options.
    2. Accepting and validating user input.
    3. Optional countdown timer per question.
    4. Shuffling questions for randomness.
    5. Running the full quiz loop.
"""
import random
import threading
import sys
from questions import get_questions
from score import calculate_percentage, get_grade, save_high_score
# ──────────────────────────────────────────────
#  DISPLAY HELPERS
# ──────────────────────────────────────────────
def display_question(question_dict, question_number, total_questions):
    """
    Displays a single question with its four options in a clean format.
    Parameters:
        question_dict   (dict): A question dictionary with keys: question, options, answer
        question_number (int) : The current question number (1-based)
        total_questions (int) : Total number of questions in the quiz
    """
    print(f"\n{'─' * 55}")
    print(f"  📝 Question {question_number} of {total_questions}")
    print(f"{'─' * 55}")
    print(f"\n  {question_dict['question']}\n")
    # Display each option (A, B, C, D) neatly
    for key in sorted(question_dict["options"].keys()):
        print(f"    {key}. {question_dict['options'][key]}")
    print()  # Blank line for spacing
def get_user_answer(time_limit=None):
    """
    Prompts the user for an answer (A/B/C/D) and validates the input.
    Optionally enforces a time limit.
    Parameters:
        time_limit (int or None): Seconds allowed per question, or None for no limit
    Returns:
        str or None: The validated answer ('A', 'B', 'C', 'D') or None if time ran out
    """
    valid_choices = {"A", "B", "C", "D"}
    timed_out = [False]   # Use a list so the inner function can modify it
    def timer_expired():
        """Called when the timer runs out."""
        timed_out[0] = True
        print(f"\n\n  ⏰ Time's up! Moving to the next question...")
    # Start the countdown timer (if a time limit is set)
    timer = None
    if time_limit is not None:
        timer = threading.Timer(time_limit, timer_expired)
        timer.start()
    while True:
        if timed_out[0]:
            return None     # No answer given in time
        try:
            if time_limit is not None:
                user_input = input(f"  ⏳ ({time_limit}s) Your answer (A/B/C/D): ").strip().upper()
            else:
                user_input = input("  👉 Your answer (A/B/C/D): ").strip().upper()
        except EOFError:
            # Handle edge case where input stream ends unexpectedly
            if timer:
                timer.cancel()
            return None
        if timed_out[0]:
            return None     # Timer expired while waiting for input
        # Validate the input
        if user_input in valid_choices:
            if timer:
                timer.cancel()      # Stop the timer since the user answered
            return user_input
        else:
            print("  ⚠️  Invalid input! Please enter A, B, C, or D.")
# ──────────────────────────────────────────────
#  DIFFICULTY SELECTION
# ──────────────────────────────────────────────
def choose_difficulty():
    """
    Asks the user to select a difficulty level.
    Returns:
        str: The chosen difficulty ('easy', 'medium', or 'hard')
    """
    print("\n" + "=" * 55)
    print("  📊 SELECT DIFFICULTY LEVEL")
    print("=" * 55)
    print("    1. 🟢 Easy   — Basics of Python")
    print("    2. 🟡 Medium — Intermediate concepts")
    print("    3. 🔴 Hard   — Advanced Python topics")
    print("=" * 55)
    # Map user choices to difficulty keys
    difficulty_map = {"1": "easy", "2": "medium", "3": "hard"}
    while True:
        choice = input("\n  Enter your choice (1/2/3): ").strip()
        if choice in difficulty_map:
            selected = difficulty_map[choice]
            print(f"\n  ✅ You selected: {selected.upper()} mode")
            return selected
        else:
            print("  ⚠️  Invalid choice! Please enter 1, 2, or 3.")
def choose_timer():
    """
    Asks the user if they want a timer per question.
    Returns:
        int or None: Time limit in seconds, or None for no timer
    """
    print("\n" + "=" * 55)
    print("  ⏱️  TIMER SETTINGS")
    print("=" * 55)
    print("    1. ❌ No timer (take your time)")
    print("    2. ⏳ 15 seconds per question")
    print("    3. ⏳ 30 seconds per question")
    print("=" * 55)
    timer_map = {"1": None, "2": 15, "3": 30}
    while True:
        choice = input("\n  Enter your choice (1/2/3): ").strip()
        if choice in timer_map:
            if timer_map[choice] is None:
                print("\n  ✅ Timer disabled — no rush!")
            else:
                print(f"\n  ✅ Timer set to {timer_map[choice]} seconds per question")
            return timer_map[choice]
        else:
            print("  ⚠️  Invalid choice! Please enter 1, 2, or 3.")
def choose_question_count(total_available):
    """
    Asks the user how many questions they want to attempt.
    Parameters:
        total_available (int): The total number of questions in the chosen category
    Returns:
        int: Number of questions the user wants to attempt
    """
    print(f"\n  📦 {total_available} questions available in this category.")
    while True:
        choice = input(f"  How many questions would you like? (1–{total_available}, or 'all'): ").strip().lower()
        if choice == "all":
            return total_available
        try:
            num = int(choice)
            if 1 <= num <= total_available:
                return num
            else:
                print(f"  ⚠️  Please enter a number between 1 and {total_available}.")
        except ValueError:
            print("  ⚠️  Invalid input! Enter a number or 'all'.")
# ──────────────────────────────────────────────
#  MAIN QUIZ ENGINE
# ──────────────────────────────────────────────
def run_quiz(player_name):
    """
    Runs the complete quiz session:
        1. Choose difficulty
        2. Choose timer settings
        3. Choose number of questions
        4. Shuffle and present questions
        5. Collect answers and track score
        6. Display results and save high score
    Parameters:
        player_name (str): The player's name for the high score record
    """
    # Step 1: Choose difficulty
    difficulty = choose_difficulty()
    # Step 2: Load questions for the selected difficulty
    questions = get_questions(difficulty)
    if not questions:
        print("  ❌ No questions found for this difficulty. Exiting.")
        return
    # Step 3: Timer settings
    time_limit = choose_timer()
    # Step 4: Choose how many questions to attempt
    num_questions = choose_question_count(len(questions))
    # Step 5: Shuffle questions for randomness and pick the desired count
    random.shuffle(questions)
    selected_questions = questions[:num_questions]
    # Initialize the score counter
    correct_count = 0
    total_questions = len(selected_questions)
    print("\n" + "🚀" * 20)
    print("  LET'S BEGIN THE QUIZ!")
    print("🚀" * 20)
    # ── Quiz Loop ──────────────────────────────
    for index, question in enumerate(selected_questions):
        # Display the question
        display_question(question, index + 1, total_questions)
        # Get the user's answer
        user_answer = get_user_answer(time_limit)
        # Check the answer
        correct_answer = question["answer"]
        if user_answer is None:
            # Time ran out
            print(f"  ❌ The correct answer was: {correct_answer}. "
                  f"{question['options'][correct_answer]}")
        elif user_answer == correct_answer:
            print("  ✅ Correct! Well done! 🎯")
            correct_count += 1
        else:
            print(f"  ❌ Wrong! The correct answer was: {correct_answer}. "
                  f"{question['options'][correct_answer]}")
    # ── Results ────────────────────────────────
    percentage = calculate_percentage(correct_count, total_questions)
    grade, remark = get_grade(percentage)
    print("\n" + "=" * 55)
    print("  📊 QUIZ RESULTS")
    print("=" * 55)
    print(f"    👤 Player       : {player_name}")
    print(f"    📚 Difficulty   : {difficulty.upper()}")
    print(f"    ✅ Correct      : {correct_count} / {total_questions}")
    print(f"    📈 Percentage   : {percentage:.1f}%")
    print(f"    🏅 Grade        : {grade}")
    print(f"    💬 Remark       : {remark}")
    print("=" * 55)
    # Save the high score
    save_high_score(player_name, correct_count, total_questions, percentage, difficulty)
    print("  💾 Score saved to high scores!")
    return correct_count, total_questions, percentage

