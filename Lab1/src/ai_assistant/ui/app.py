import questionary

from .styles import console, print_header, print_section, print_success, print_error

from ..agents.campus import run_campus_agent
from ..agents.timetable import demo_rule_change, run_timetable_agent
from ..agents.tutor import run_tutor_agent

MENU_CHOICES = [
    ("1. Study Timetable Recommender", "timetable"),
    ("2. Smart Campus Management", "campus"),
    ("3. Adaptive AI Tutor", "tutor"),
    ("4. Rule Change Demo", "rule_change"),
    ("5. Exit", "exit"),
]


async def main_menu():
    while True:
        console.clear()
        print_header("VIT AI ASSISTANT — BACSE205 Assessment 1")
        print_section("Main Menu")

        choice = await questionary.select(
            "Select an agent:",
            choices=[questionary.Choice(title, value=val) for title, val in MENU_CHOICES],
            use_indicator=True,
            style=questionary.Style([
                ("selected", "fg:blue bold"),
                ("pointer", "fg:cyan bold"),
                ("highlighted", "fg:cyan"),
            ]),
        ).ask_async()

        if choice == "exit" or choice is None:
            console.print("\n[subtle]Goodbye![/subtle]")
            break

        try:
            if choice == "timetable":
                await run_timetable_agent()
            elif choice == "campus":
                await run_campus_agent()
            elif choice == "tutor":
                await run_tutor_agent()
            elif choice == "rule_change":
                await run_rule_change_demo()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[subtle]Session interrupted. Returning to menu.[/subtle]")
        except Exception as e:
            print_error(f"Error: {e}")

        await questionary.press_any_key_to_continue().ask_async()


async def run_rule_change_demo():
    print_header("RULE CHANGE DEMONSTRATION")
    print_section("Comparing MAX_SUBJECT_HOURS_DAILY: 3.0 → 2.0")
    demo_rule_change()
    print_success("Demo complete")
