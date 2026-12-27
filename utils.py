import os
from datetime import datetime


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_header(title):
    print("=" * 55)
    print(f"          {title}")
    print("=" * 55)


def print_separator():
    print("-" * 55)


def get_valid_input(prompt, valid_options=None, allow_empty=False):
    while True:
        value = input(prompt).strip()
        if not value and not allow_empty:
            print("Input cannot be empty.")
            continue
        if value and valid_options and value not in valid_options:
            print(f"Invalid input. Valid options: {', '.join(valid_options)}")
            continue
        return value


def get_valid_date(prompt, allow_empty=False):
    while True:
        value = get_valid_input(prompt, allow_empty=allow_empty)
        if not value:
            return value
        try:
            # Deadlines are compared as text, so require the zero-padded form.
            if datetime.strptime(value, "%Y-%m-%d").date().isoformat() == value:
                return value
        except ValueError:
            pass
        print("Invalid date. Use YYYY-MM-DD, for example 2026-01-31.")


def get_yes_no(prompt):
    while True:
        value = input(prompt).strip().lower()
        if value in ["y", "yes"]:
            return True
        if value in ["n", "no"]:
            return False
        print("Please enter y (yes) or n (no).")
