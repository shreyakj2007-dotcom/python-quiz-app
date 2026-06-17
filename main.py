"""
main.py - Program Entry Point for the Quiz Application
========================================================
This is the main file that runs the Quiz Application.
It displays the welcome screen, handles the main menu,
and controls the overall program flow.
How to Run:
    python main.py
"""
from quiz import run_quiz
from score import display_high_scores
# ──────────────────────────────────────────────
#  WELCOME & GOODBYE MESSAGES
# ──────────────────────────────────────────────
def display_welcome():
    """
    Displays a stylish welcome message when the program starts.
    """
    print("\n" + "=" * 55)
    print("  ╔═══════════════════════════════════════════════╗")
    print("  ║                                               ║")
    print("  ║      🐍  PYTHON QUIZ APPLICATION  🐍         ║")
    print("  ║                                               ║")
    print("  ║   Test your Python knowledge with fun         ║")
    print("  ║   multiple-choice questions!                  ║")
    print("  ║                                               ║")
    print("  ║   Features:                                   ║")
    print("  ║     • 3 Difficulty Levels (Easy/Medium/Hard)  ║")
    print("  ║     • Randomized Questions                    ║")
    print("  ║     • Optional Timer Mode                     ║")
    print("  ║     • High Score Leaderboard                  ║")
    print("  ║                                               ║")
    print("  ╚═══════════════════════════════════════════════╝")
    print("=" * 55)
def display_goodbye():
    """
    Displays a farewell message when the user exits.
    """
    print("\n" + "=" * 55)
    print("  ╔═══════════════════════════════════════════════╗")
    print("  ║                                               ║")
    print("  ║   🎓 Thank you for playing!                  ║")
    print("  ║   Keep learning Python and come back soon!    ║")
    print("  ║                                               ║")
    print("  ║   Made with ❤️  as a Python Mini Project      ║")
    print("  ║                                               ║")
    print("  ╚═══════════════════════════════════════════════╝")
    print("=" * 55 + "\n")
# ──────────────────────────────────────────────
#  MAIN MENU
# ──────────────────────────────────────────────
def display_menu():
    """
    Displays the main menu options.
    """
    print("\n" + "─" * 55)
    print("  📋 MAIN MENU")
    print("─" * 55)
    print("    1. 🎮 Start Quiz")
    print("    2. 🏆 View High Scores")
    print("    3. 🚪 Exit")
    print("─" * 55)
def get_player_name():
    """
    Asks the user for their name.
    Returns:
        str: The player's name (defaults to 'Player' if left empty)
    """
    name = input("\n  👤 Enter your name: ").strip()
    if not name:
        name = "Player"     # Default name if the user presses Enter
    return name
# ──────────────────────────────────────────────
#  MAIN PROGRAM LOOP
# ──────────────────────────────────────────────
def main():
    """
    The main function that runs the entire application.
    Uses a while loop to keep the program running until
    the user chooses to exit.
    """
    # Show the welcome screen
    display_welcome()
    # Get the player's name
    player_name = get_player_name()
    print(f"\n  👋 Welcome, {player_name}! Let's test your Python skills!\n")
    # Main menu loop — keeps running until the user exits
    while True:
        display_menu()
        choice = input("\n  Enter your choice (1/2/3): ").strip()
        if choice == "1":
            # Start a new quiz
            run_quiz(player_name)
            # Ask if the user wants to play again
            print("\n" + "─" * 55)
            again = input("  🔁 Would you like to play again? (yes/no): ").strip().lower()
            if again not in ("yes", "y"):
                display_goodbye()
                break
        elif choice == "2":
            # Show the high scores leaderboard
            display_high_scores()
        elif choice == "3":
            # Exit the application
            display_goodbye()
            break
        else:
            print("  ⚠️  Invalid choice! Please enter 1, 2, or 3.")
# ──────────────────────────────────────────────
#  PROGRAM ENTRY POINT
# ──────────────────────────────────────────────
# The code below runs only when this file is executed directly
# (not when it is imported as a module).
if __name__ == "__main__":
    main()
