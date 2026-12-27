from datetime import datetime
from storage import load_projects, load_tasks, save_tasks
from logger import log_event
import utils


def generate_task_id(tasks):
    if not tasks:
        return 1
    return max(t["id"] for t in tasks) + 1


def add_task():
    utils.print_header("Add New Task")
    projects = load_projects()
    if not projects:
        print("You must create a project first.")
        return

    print("Available projects:")
    for p in projects:
        print(f"  {p['id']}. {p['name']} ({p['status']})")

    try:
        pid = int(utils.get_valid_input("Enter project ID: "))
    except ValueError:
        print("Invalid ID.")
        return

    project_exists = False
    for p in projects:
        if p["id"] == pid:
            project_exists = True
            break

    if not project_exists:
        print("Project with this ID does not exist.")
        return

    title = utils.get_valid_input("Task title: ")
    description = utils.get_valid_input("Description: ", allow_empty=True)
    priority = utils.get_valid_input("Priority (Low/Medium/High): ", valid_options=["Low", "Medium", "High"])
    deadline = utils.get_valid_date("Deadline (YYYY-MM-DD): ")

    tasks = load_tasks()
    task = {
        "id": generate_task_id(tasks),
        "project_id": pid,
        "title": title,
        "description": description,
        "priority": priority,
        "status": "Todo",
        "deadline": deadline,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    tasks.append(task)
    if save_tasks(tasks):
        log_event(f"CREATE TASK [{task['id']}] {title} (Project: {pid})")
        print(f"Task '{title}' added successfully.")
    else:
        print("Error saving task.")


def edit_task():
    utils.print_header("Edit Task")
    tasks = load_tasks()

    try:
        tid = int(utils.get_valid_input("Enter task ID: "))
    except ValueError:
        print("Invalid ID.")
        return

    for t in tasks:
        if t["id"] == tid:
            print(f"Editing Task: {t['title']}")
            title = utils.get_valid_input(f"New title (previous: {t['title']}): ", allow_empty=True)
            description = utils.get_valid_input(f"New description (previous: {t['description']}): ", allow_empty=True)
            priority_input = utils.get_valid_input(f"New priority (Low/Medium/High) (previous: {t['priority']}): ", valid_options=["Low", "Medium", "High"], allow_empty=True)
            deadline = utils.get_valid_date(f"New deadline (YYYY-MM-DD) (previous: {t['deadline']}): ", allow_empty=True)

            if title:
                t["title"] = title
            if description:
                t["description"] = description
            if priority_input:
                t["priority"] = priority_input
            if deadline:
                t["deadline"] = deadline

            if save_tasks(tasks):
                log_event(f"EDIT TASK [{tid}] {t['title']}")
                print("Task updated successfully.")
            else:
                print("Error saving.")
            return

    print("Task not found.")


def delete_task():
    utils.print_header("Delete Task")
    tasks = load_tasks()

    try:
        tid = int(utils.get_valid_input("Enter task ID: "))
    except ValueError:
        print("Invalid ID.")
        return

    for i, t in enumerate(tasks):
        if t["id"] == tid:
            if utils.get_yes_no(f"Are you sure you want to delete task '{t['title']}'? (y/n): "):
                removed = tasks.pop(i)
                save_tasks(tasks)
                log_event(f"DELETE TASK [{tid}] {removed['title']}")
                print("Task deleted successfully.")
            else:
                print("Operation cancelled.")
            return

    print("Task not found.")


def change_task_status():
    utils.print_header("Change Task Status")
    tasks = load_tasks()

    try:
        tid = int(utils.get_valid_input("Enter task ID: "))
    except ValueError:
        print("Invalid ID.")
        return

    for t in tasks:
        if t["id"] == tid:
            print(f"Current status: {t['status']}")
            status = utils.get_valid_input("New status (Todo/In Progress/Done): ", valid_options=["Todo", "In Progress", "Done"])
            old_status = t["status"]
            t["status"] = status
            if save_tasks(tasks):
                log_event(f"CHANGE TASK STATUS [{tid}] {t['title']}: {old_status} -> {status}")
                print("Task status changed successfully.")
            else:
                print("Error saving.")
            return

    print("Task not found.")


def move_task_to_project():
    utils.print_header("Move Task Between Projects")
    tasks = load_tasks()
    projects = load_projects()

    try:
        tid = int(utils.get_valid_input("Enter task ID: "))
    except ValueError:
        print("Invalid ID.")
        return

    for t in tasks:
        if t["id"] == tid:
            print(f"Task: {t['title']} (Current project: {t['project_id']})")
            print("Available projects:")
            for p in projects:
                print(f"  {p['id']}. {p['name']}")

            try:
                new_pid = int(utils.get_valid_input("Enter new project ID: "))
            except ValueError:
                print("Invalid ID.")
                return

            project_exists = False
            for p in projects:
                if p["id"] == new_pid:
                    project_exists = True
                    break

            if not project_exists:
                print("Project with this ID does not exist.")
                return

            old_pid = t["project_id"]
            t["project_id"] = new_pid
            if save_tasks(tasks):
                log_event(f"MOVE TASK [{tid}] {t['title']}: Project {old_pid} -> {new_pid}")
                print("Task moved successfully.")
            else:
                print("Error saving.")
            return

    print("Task not found.")


def list_tasks_by_project():
    utils.print_header("List Tasks of a Project")
    projects = load_projects()
    if not projects:
        print("No projects found.")
        return

    print("Available projects:")
    for p in projects:
        print(f"  {p['id']}. {p['name']}")

    try:
        pid = int(utils.get_valid_input("Enter project ID: "))
    except ValueError:
        print("Invalid ID.")
        return

    project_exists = False
    for p in projects:
        if p["id"] == pid:
            project_exists = True
            print(f"\nProject: {p['name']}")
            break

    if not project_exists:
        print("Project with this ID does not exist.")
        return

    tasks = load_tasks()
    project_tasks = [t for t in tasks if t["project_id"] == pid]

    if not project_tasks:
        print("No tasks for this project.")
        return

    print(f"{'ID':<5} {'Title':<25} {'Priority':<10} {'Status':<15} {'Deadline':<15}")
    utils.print_separator()
    for t in project_tasks:
        print(f"{t['id']:<5} {t['title']:<25} {t['priority']:<10} {t['status']:<15} {t['deadline']:<15}")


def filter_tasks():
    utils.print_header("Filter and Search Tasks")
    tasks = load_tasks()
    if not tasks:
        print("No tasks found.")
        return

    filtered = tasks[:]

    status_filter = utils.get_valid_input("Filter by status (Todo/In Progress/Done) (empty = all): ", allow_empty=True)
    if status_filter:
        filtered = [t for t in filtered if t["status"] == status_filter]

    priority_filter = utils.get_valid_input("Filter by priority (Low/Medium/High) (empty = all): ", allow_empty=True)
    if priority_filter:
        filtered = [t for t in filtered if t["priority"] == priority_filter]

    deadline_filter = utils.get_valid_input("Filter by deadline (YYYY-MM-DD) (empty = all): ", allow_empty=True)
    if deadline_filter:
        filtered = [t for t in filtered if t["deadline"] == deadline_filter]

    search_text = utils.get_valid_input("Search in title and description (empty = skip): ", allow_empty=True)
    if search_text:
        search_lower = search_text.lower()
        filtered = [t for t in filtered if search_lower in t["title"].lower() or search_lower in t["description"].lower()]

    project_name_filter = utils.get_valid_input("Filter by project name (empty = all): ", allow_empty=True)
    if project_name_filter:
        projects = load_projects()
        project_ids = [p["id"] for p in projects if project_name_filter.lower() in p["name"].lower()]
        filtered = [t for t in filtered if t["project_id"] in project_ids]

    if not filtered:
        print("No tasks match the filters.")
        return

    projects = load_projects()
    project_names = {p["id"]: p["name"] for p in projects}

    print(f"{'ID':<5} {'Title':<25} {'Priority':<10} {'Status':<15} {'Deadline':<15} {'Project':<15}")
    utils.print_separator()
    for t in filtered:
        pname = project_names.get(t["project_id"], "Unknown")
        print(f"{t['id']:<5} {t['title']:<25} {t['priority']:<10} {t['status']:<15} {t['deadline']:<15} {pname:<15}")


def task_menu():
    while True:
        utils.print_header("Task Management")
        print("1. Add Task")
        print("2. List Tasks of a Project")
        print("3. Edit Task")
        print("4. Delete Task")
        print("5. Change Task Status")
        print("6. Move Task Between Projects")
        print("7. Filter and Search Tasks")
        print("8. Back to Main Menu")
        print("=" * 55)

        choice = utils.get_valid_input("Your choice: ", valid_options=["1", "2", "3", "4", "5", "6", "7", "8"])

        if choice == "1":
            add_task()
        elif choice == "2":
            list_tasks_by_project()
        elif choice == "3":
            edit_task()
        elif choice == "4":
            delete_task()
        elif choice == "5":
            change_task_status()
        elif choice == "6":
            move_task_to_project()
        elif choice == "7":
            filter_tasks()
        elif choice == "8":
            break

        if choice != "8":
            print()
            input("Press Enter to continue...")
