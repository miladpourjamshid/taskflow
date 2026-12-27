from datetime import datetime
from storage import load_projects, load_tasks, save_projects, save_tasks
from logger import log_event
import utils


def generate_project_id(projects):
    if not projects:
        return 1
    return max(p["id"] for p in projects) + 1


def create_project():
    utils.print_header("Create New Project")
    projects = load_projects()

    name = utils.get_valid_input("Project name: ")
    description = utils.get_valid_input("Description: ", allow_empty=True)

    project = {
        "id": generate_project_id(projects),
        "name": name,
        "description": description,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Active",
    }

    projects.append(project)
    if save_projects(projects):
        log_event(f"CREATE PROJECT [{project['id']}] {name}")
        print(f"Project '{name}' created successfully.")
    else:
        print("Error saving project.")


def list_projects():
    utils.print_header("Project List")
    projects = load_projects()
    if not projects:
        print("No projects found.")
        return

    print(f"{'ID':<5} {'Name':<20} {'Status':<12} {'Created At':<20}")
    utils.print_separator()
    for p in projects:
        print(f"{p['id']:<5} {p['name']:<20} {p['status']:<12} {p['created_at']:<20}")


def view_project_detail():
    projects = load_projects()
    pid = utils.get_valid_input("Enter project ID: ")

    try:
        pid = int(pid)
    except ValueError:
        print("Invalid ID.")
        return

    project = None
    for p in projects:
        if p["id"] == pid:
            project = p
            break

    if not project:
        print("Project with this ID does not exist.")
        return

    utils.print_header(f"Project Details: {project['name']}")
    print(f"ID:          {project['id']}")
    print(f"Name:        {project['name']}")
    print(f"Description: {project['description']}")
    print(f"Status:      {project['status']}")
    print(f"Created At:  {project['created_at']}")


def edit_project():
    utils.print_header("Edit Project")
    projects = load_projects()
    pid = utils.get_valid_input("Enter project ID: ")

    try:
        pid = int(pid)
    except ValueError:
        print("Invalid ID.")
        return

    for p in projects:
        if p["id"] == pid:
            print(f"Editing: {p['name']}")
            name = utils.get_valid_input(f"New name (previous: {p['name']}): ", allow_empty=True)
            description = utils.get_valid_input(f"New description (previous: {p['description']}): ", allow_empty=True)

            if name:
                p["name"] = name
            if description:
                p["description"] = description

            if save_projects(projects):
                log_event(f"EDIT PROJECT [{pid}] {p['name']}")
                print("Project updated successfully.")
            else:
                print("Error saving.")
            return

    print("Project with this ID does not exist.")


def delete_project():
    utils.print_header("Delete Project")
    projects = load_projects()
    pid = utils.get_valid_input("Enter project ID: ")

    try:
        pid = int(pid)
    except ValueError:
        print("Invalid ID.")
        return

    for i, p in enumerate(projects):
        if p["id"] == pid:
            tasks = load_tasks()
            remaining_tasks = [t for t in tasks if t["project_id"] != pid]
            task_count = len(tasks) - len(remaining_tasks)
            if utils.get_yes_no(
                f"Are you sure you want to delete '{p['name']}' and its {task_count} task(s)? (y/n): "
            ):
                removed = projects.pop(i)
                if not save_tasks(remaining_tasks):
                    print("Error deleting project.")
                    return
                if not save_projects(projects):
                    save_tasks(tasks)
                    print("Error deleting project.")
                    return
                log_event(f"DELETE PROJECT [{pid}] {removed['name']} ({task_count} task(s))")
                print("Project deleted successfully.")
            else:
                print("Operation cancelled.")
            return

    print("Project with this ID does not exist.")


def search_projects():
    utils.print_header("Search Projects")
    projects = load_projects()
    keyword = utils.get_valid_input("Enter keyword to search in project name: ").lower()

    found = [p for p in projects if keyword in p["name"].lower()]
    if not found:
        print("No projects found.")
        return

    print(f"{'ID':<5} {'Name':<20} {'Status':<12}")
    utils.print_separator()
    for p in found:
        print(f"{p['id']:<5} {p['name']:<20} {p['status']:<12}")


def toggle_project_status():
    utils.print_header("Toggle Project Status")
    projects = load_projects()
    pid = utils.get_valid_input("Enter project ID: ")

    try:
        pid = int(pid)
    except ValueError:
        print("Invalid ID.")
        return

    for p in projects:
        if p["id"] == pid:
            p["status"] = "Completed" if p["status"] == "Active" else "Active"
            save_projects(projects)
            log_event(f"TOGGLE PROJECT STATUS [{pid}] -> {p['status']}")
            print(f"Project status changed to '{p['status']}'.")
            return

    print("Project with this ID does not exist.")


def get_project_name(pid):
    projects = load_projects()
    for p in projects:
        if p["id"] == pid:
            return p["name"]
    return "Unknown"


def project_menu():
    while True:
        utils.print_header("Project Management")
        print("1. Create New Project")
        print("2. List Projects")
        print("3. View Project Details")
        print("4. Edit Project")
        print("5. Delete Project")
        print("6. Search Projects")
        print("7. Toggle Project Status")
        print("8. Back to Main Menu")
        print("=" * 55)

        choice = utils.get_valid_input("Your choice: ", valid_options=["1", "2", "3", "4", "5", "6", "7", "8"])

        if choice == "1":
            create_project()
        elif choice == "2":
            list_projects()
        elif choice == "3":
            view_project_detail()
        elif choice == "4":
            edit_project()
        elif choice == "5":
            delete_project()
        elif choice == "6":
            search_projects()
        elif choice == "7":
            toggle_project_status()
        elif choice == "8":
            break

        if choice != "8":
            print()
            input("Press Enter to continue...")
