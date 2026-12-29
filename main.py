"""Terminal interface for the File Integrity Monitoring (FIM) system."""

from fim import create_baseline, scan_for_changes, update_baseline


def display_menu():
    """Display the main terminal menu."""
    print("\n========================================")
    print("     FILE INTEGRITY MONITORING SYSTEM")
    print("========================================\n")
    print("1. Create Baseline")
    print("2. Scan for File Changes")
    print("3. Update Baseline")
    print("4. Exit\n")
    print("========================================\n")


def main():
    """Run the main application loop."""
    while True:
        display_menu()
        try:
            choice = input("Enter your choice: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nExiting File Integrity Monitoring System. Goodbye!")
            break

        if choice == "1":
            folder_path = input("\nEnter the path of the folder to create a baseline for: ")
            create_baseline(folder_path)
        elif choice == "2":
            folder_path = input("\nEnter the path of the monitored folder: ")
            scan_for_changes(folder_path)
        elif choice == "3":
            folder_path = input("\nEnter the path of the monitored folder: ")
            update_baseline(folder_path)
        elif choice == "4":
            print("\nExiting File Integrity Monitoring System. Goodbye!")
            break
        else:
            print("\n[ERROR] Invalid choice. Please enter a number between 1 and 4.")


if __name__ == "__main__":
    main()
