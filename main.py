import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from datetime import datetime
from storage import StorageError, load_projects, load_tasks
from logger import log_event
from project_manager import project_menu, get_project_name
from task_manager import task_menu
import utils


def show_reports():
    utils.print_header("Reports")
    projects = load_projects()
    tasks = load_tasks()

    total_projects = len(projects)
    total_tasks = len(tasks)
    done_tasks = sum(1 for t in tasks if t["status"] == "Done")
    in_progress_tasks = sum(1 for t in tasks if t["status"] == "In Progress")
    pending_tasks = sum(1 for t in tasks if t["status"] == "Todo")

    print(f"Total Projects: {total_projects}")
    print(f"Total Tasks: {total_tasks}")
    utils.print_separator()
    print(f"Completed Tasks (Done): {done_tasks}")
    print(f"In Progress Tasks: {in_progress_tasks}")
    print(f"Pending Tasks (Todo): {pending_tasks}")
    utils.print_separator()

    print("Tasks per Project:")
    project_names = {}
    for p in projects:
        project_names[p["id"]] = p["name"]
        count = sum(1 for t in tasks if t["project_id"] == p["id"])
        print(f"  - {p['name']}: {count} Task(s)")

    utils.print_separator()

    if project_names:
        task_count_per_project = {}
        for t in tasks:
            pid = t["project_id"]
            task_count_per_project[pid] = task_count_per_project.get(pid, 0) + 1

        if task_count_per_project:
            max_project_id = max(task_count_per_project, key=task_count_per_project.get)
            max_project_name = project_names.get(max_project_id, "Unknown")
            print(f"Project '{max_project_name}' has the most tasks ({task_count_per_project[max_project_id]}).")

    utils.print_separator()

    print("Completed Projects:")
    completed_projects = [p for p in projects if p["status"] == "Completed"]
    if completed_projects:
        for p in completed_projects:
            print(f"  - {p['name']}")
    else:
        print("  No completed projects.")

    print()
    print("Overdue Tasks (past deadline and not Done):")
    today = datetime.now().strftime("%Y-%m-%d")
    overdue_tasks = [t for t in tasks if t["deadline"] < today and t["status"] != "Done"]
    if overdue_tasks:
        for t in overdue_tasks:
            pname = project_names.get(t["project_id"], "Unknown")
            print(f"  - [{pname}] {t['title']} (Deadline: {t['deadline']}, Status: {t['status']})")
    else:
        print("  No overdue tasks.")


def export_report():
    utils.print_header("Export Report to Text File")
    projects = load_projects()
    tasks = load_tasks()

    try:
        filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write("=" * 50 + "\n")
            f.write("          TaskFlow Report\n")
            f.write("=" * 50 + "\n\n")

            total_projects = len(projects)
            total_tasks = len(tasks)
            done_tasks = sum(1 for t in tasks if t["status"] == "Done")
            in_progress_tasks = sum(1 for t in tasks if t["status"] == "In Progress")
            pending_tasks = sum(1 for t in tasks if t["status"] == "Todo")

            f.write(f"Total Projects: {total_projects}\n")
            f.write(f"Total Tasks: {total_tasks}\n")
            f.write(f"Completed Tasks (Done): {done_tasks}\n")
            f.write(f"In Progress Tasks: {in_progress_tasks}\n")
            f.write(f"Pending Tasks (Todo): {pending_tasks}\n\n")

            f.write("Tasks per Project:\n")
            project_names = {}
            for p in projects:
                project_names[p["id"]] = p["name"]
                count = sum(1 for t in tasks if t["project_id"] == p["id"])
                f.write(f"  - {p['name']}: {count} Task(s)\n")

            f.write("\nCompleted Projects:\n")
            for p in projects:
                if p["status"] == "Completed":
                    f.write(f"  - {p['name']}\n")

            today = datetime.now().strftime("%Y-%m-%d")
            overdue = [t for t in tasks if t["deadline"] < today and t["status"] != "Done"]
            f.write(f"\nOverdue Tasks ({len(overdue)} items):\n")
            for t in overdue:
                pname = project_names.get(t["project_id"], "Unknown")
                f.write(f"  - [{pname}] {t['title']} (Deadline: {t['deadline']})\n")

        print(f"Report saved to '{filename}'.")
        log_event(f"EXPORT REPORT to {filename}")
    except Exception:
        print("Error saving report.")


def backup_data():
    utils.print_header("Backup Data")
    import shutil
    import os
    from storage import DATA_DIR

    backup_dir = os.path.join(DATA_DIR, "backup")
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    files_to_backup = ["projects.json", "tasks.json", "logs.txt"]
    try:
        for filename in files_to_backup:
            src = os.path.join(DATA_DIR, filename)
            if os.path.exists(src):
                dst = os.path.join(backup_dir, f"{filename}.{timestamp}")
                shutil.copy2(src, dst)
        print("Backup completed in 'data/backup' folder.")
        log_event("BACKUP completed")
    except Exception:
        print("Error during backup.")


def sort_tasks():
    utils.print_header("Sort Tasks")
    tasks = load_tasks()
    if not tasks:
        print("No tasks found.")
        return

    print("1. Sort by Deadline")
    print("2. Sort by Priority")
    choice = utils.get_valid_input("Your choice: ", valid_options=["1", "2"])

    if choice == "1":
        sorted_tasks = sorted(tasks, key=lambda t: t["deadline"])
        sort_type = "deadline"
    else:
        priority_order = {"High": 0, "Medium": 1, "Low": 2}
        sorted_tasks = sorted(tasks, key=lambda t: priority_order.get(t["priority"], 3))
        sort_type = "priority"

    projects = load_projects()
    project_names = {p["id"]: p["name"] for p in projects}

    print(f"{'ID':<5} {'Title':<25} {'Priority':<10} {'Status':<15} {'Deadline':<15} {'Project':<15}")
    utils.print_separator()
    for t in sorted_tasks:
        pname = project_names.get(t["project_id"], "Unknown")
        print(f"{t['id']:<5} {t['title']:<25} {t['priority']:<10} {t['status']:<15} {t['deadline']:<15} {pname:<15}")

    log_event(f"SORT TASKS by {sort_type}")


import os


def main():
    log_event("PROGRAM START")
    utils.clear_screen()

    while True:
        utils.print_header("TaskFlow CLI - Task & Project Management System")
        print("1. Project Management")
        print("2. Task Management")
        print("3. Filter and Search Tasks")
        print("4. Reports")
        print("5. Export Report to File")
        print("6. Sort Tasks")
        print("7. Backup")
        print("8. Exit")
        print("=" * 55)

        choice = utils.get_valid_input("Your choice: ", valid_options=["1", "2", "3", "4", "5", "6", "7", "8"])

        try:
            if choice == "1":
                project_menu()
            elif choice == "2":
                task_menu()
            elif choice == "3":
                from task_manager import filter_tasks
                filter_tasks()
            elif choice == "4":
                show_reports()
            elif choice == "5":
                export_report()
            elif choice == "6":
                sort_tasks()
            elif choice == "7":
                backup_data()
        except StorageError as exc:
            log_event(f"STORAGE ERROR {exc}")
            print(exc)
            print("Nothing was changed. Repair the file or restore a copy from 'data/backup'.")

        if choice == "8":
            log_event("PROGRAM END")
            print("Goodbye!")
            break

        if choice != "8":
            print()
            input("Press Enter to continue...")
            utils.clear_screen()


if __name__ == "__main__":
    main()
