"""Core functions for the File Integrity Monitoring (FIM) system."""

import hashlib
import json
import os
from pathlib import Path

BASELINE_FILE = Path(__file__).resolve().parent / "baseline.json"
HASH_CHUNK_SIZE = 65536


def calculate_sha256(file_path):
    """Calculate and return the SHA-256 hex digest of a file."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as file_obj:
        for chunk in iter(lambda: file_obj.read(HASH_CHUNK_SIZE), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()


def validate_directory(folder_path):
    """Validate that the provided path exists and is a directory.

    Returns a resolved Path object if valid, or None otherwise.
    """
    cleaned_path = folder_path.strip().strip('"').strip("'")
    if not cleaned_path:
        print("\n[ERROR] Directory path cannot be empty.")
        return None

    target_dir = Path(cleaned_path)

    try:
        if not target_dir.exists():
            print(f"\n[ERROR] Directory does not exist: {cleaned_path}")
            return None
        if not target_dir.is_dir():
            print(f"\n[ERROR] Path is not a directory: {cleaned_path}")
            return None
        return target_dir.resolve()
    except OSError as exc:
        print(f"\n[ERROR] Unable to access directory '{cleaned_path}': {exc}")
        return None


def scan_directory(target_dir, baseline_path=BASELINE_FILE):
    """Recursively scan a directory and calculate SHA-256 hashes for all files.

    Skips baseline.json if it resides inside the monitored directory.
    Returns a tuple: (file_hashes, unreadable_files), where:
      - file_hashes is a dict mapping normalized relative paths to SHA-256 hashes.
      - unreadable_files is a dict mapping normalized relative paths to error messages.
    """
    file_hashes = {}
    unreadable_files = {}
    resolved_baseline = Path(baseline_path).resolve()

    def handle_walk_error(error):
        """Record directories that cannot be accessed during os.walk."""
        error_path = error.filename or str(target_dir)
        try:
            rel_path = Path(error_path).resolve().relative_to(target_dir).as_posix()
        except ValueError:
            rel_path = str(error_path)
        unreadable_files[rel_path] = f"Directory access error: {error.strerror or error}"

    for root, _, filenames in os.walk(target_dir, onerror=handle_walk_error):
        root_path = Path(root)
        for filename in filenames:
            full_path = root_path / filename

            try:
                resolved_file = full_path.resolve()
            except OSError as exc:
                try:
                    rel_path = full_path.relative_to(target_dir).as_posix()
                except ValueError:
                    rel_path = str(full_path)
                unreadable_files[rel_path] = str(exc)
                continue

            # Never hash or monitor the baseline file itself.
            if resolved_file == resolved_baseline:
                continue

            rel_path = full_path.relative_to(target_dir).as_posix()

            try:
                file_hashes[rel_path] = calculate_sha256(full_path)
            except PermissionError:
                unreadable_files[rel_path] = "Permission denied"
            except FileNotFoundError:
                unreadable_files[rel_path] = "File became unavailable during scan"
            except OSError as exc:
                unreadable_files[rel_path] = str(exc)

    return file_hashes, unreadable_files


def save_baseline(data, baseline_path=BASELINE_FILE):
    """Save the baseline dictionary to baseline.json.

    Returns True if saved successfully, False otherwise.
    """
    try:
        with open(baseline_path, "w", encoding="utf-8") as file_obj:
            json.dump(data, file_obj, indent=4, sort_keys=True)
        return True
    except OSError as exc:
        print(f"\n[ERROR] Failed to save baseline file: {exc}")
        return False


def load_baseline(baseline_path=BASELINE_FILE):
    """Load the baseline dictionary from baseline.json.

    Returns a tuple: (baseline_data, error_message).
    """
    path = Path(baseline_path)
    if not path.exists():
        return None, f"Baseline file not found: {path.name}. Please create a baseline first."

    try:
        with open(path, "r", encoding="utf-8") as file_obj:
            data = json.load(file_obj)
    except json.JSONDecodeError as exc:
        return None, f"Baseline file '{path.name}' contains invalid JSON: {exc}"
    except OSError as exc:
        return None, f"Unable to read baseline file '{path.name}': {exc}"

    if not isinstance(data, dict):
        return None, f"Baseline file '{path.name}' has an invalid format (expected a JSON object)."

    # Validate that keys and values are strings.
    for key, value in data.items():
        if not isinstance(key, str) or not isinstance(value, str):
            return None, (
                f"Baseline file '{path.name}' contains invalid entries "
                "(expected file path to SHA-256 hash strings)."
            )

    return data, None


def get_confirmation(prompt_message):
    """Ask the user for explicit yes/no confirmation."""
    while True:
        response = input(prompt_message).strip().lower()
        if response == "yes":
            return True
        if response == "no":
            return False
        print("Invalid input. Please enter 'yes' or 'no'.")


def compare_with_baseline(baseline, current_hashes, unreadable_files):
    """Compare current file hashes against the saved baseline.

    Unreadable files are kept separate and are never classified as deleted or new.
    Returns a dict with sorted lists for modified, new, and deleted files.
    """
    modified = []
    new_files = []
    deleted = []

    for rel_path, current_hash in current_hashes.items():
        if rel_path not in baseline:
            new_files.append(rel_path)
        elif baseline[rel_path] != current_hash:
            modified.append(rel_path)

    for rel_path in baseline:
        if rel_path not in current_hashes and rel_path not in unreadable_files:
            deleted.append(rel_path)

    return {
        "modified": sorted(modified),
        "new": sorted(new_files),
        "deleted": sorted(deleted),
    }


def _print_unreadable_files(unreadable_files):
    """Display files or directories that could not be read during scanning."""
    if not unreadable_files:
        return
    print("\nUnreadable items:")
    for rel_path in sorted(unreadable_files):
        print(f"  [UNREADABLE] {rel_path} ({unreadable_files[rel_path]})")


def create_baseline(folder_path, baseline_path=BASELINE_FILE):
    """Create a new baseline for the specified directory."""
    target_dir = validate_directory(folder_path)
    if target_dir is None:
        return

    path = Path(baseline_path)
    if path.exists():
        existing_data, error = load_baseline(baseline_path)
        if error is not None or existing_data:
            print(
                "\nWARNING: An existing baseline file was found. "
                "Creating a new baseline will replace it."
            )
            if not get_confirmation("\nAre you sure you want to continue? (yes/no): "):
                print("\nBaseline creation cancelled. Existing baseline was not modified.")
                return

    print(f"\nScanning directory: {target_dir}")
    file_hashes, unreadable_files = scan_directory(target_dir, baseline_path)

    if not save_baseline(file_hashes, baseline_path):
        return

    print(f"\nFiles processed: {len(file_hashes)}")
    if unreadable_files:
        print(f"Unreadable items: {len(unreadable_files)}")
        _print_unreadable_files(unreadable_files)
        print("\nBaseline created with warnings (incomplete scan due to unreadable items).")
    else:
        print("\nBaseline created successfully.")


def scan_for_changes(folder_path, baseline_path=BASELINE_FILE):
    """Scan a directory and compare its current state against the baseline."""
    target_dir = validate_directory(folder_path)
    if target_dir is None:
        return

    baseline, error = load_baseline(baseline_path)
    if error is not None:
        print(f"\n[ERROR] {error}")
        return

    if not baseline:
        print("\n[WARNING] The baseline is empty. Please create a baseline first.")
        return

    print(f"\nScanning directory: {target_dir}")
    current_hashes, unreadable_files = scan_directory(target_dir, baseline_path)
    results = compare_with_baseline(baseline, current_hashes, unreadable_files)

    modified = results["modified"]
    new_files = results["new"]
    deleted = results["deleted"]
    has_changes = bool(modified or new_files or deleted)
    is_incomplete = bool(unreadable_files)

    print("\n========================================")
    print("          SCAN RESULTS")
    print("========================================\n")

    if not has_changes and not is_incomplete:
        print("NO CHANGES DETECTED.\n")
        print("FILE INTEGRITY VERIFIED.\n")
        print("========================================")
        return

    for rel_path in modified:
        print(f"[MODIFIED] {rel_path}\n")

    for rel_path in new_files:
        print(f"[NEW FILE] {rel_path}\n")

    for rel_path in deleted:
        print(f"[DELETED] {rel_path}\n")

    for rel_path in sorted(unreadable_files):
        print(f"[UNREADABLE] {rel_path} ({unreadable_files[rel_path]})\n")

    print("========================================")
    print("          SCAN SUMMARY")
    print("========================================\n")
    print(f"Modified Files : {len(modified)}")
    print(f"New Files      : {len(new_files)}")
    print(f"Deleted Files  : {len(deleted)}")
    if is_incomplete:
        print(f"Unreadable     : {len(unreadable_files)}")

    if has_changes and is_incomplete:
        status = "CHANGES DETECTED (SCAN INCOMPLETE)"
    elif has_changes:
        status = "CHANGES DETECTED"
    else:
        status = "SCAN INCOMPLETE (FILE INTEGRITY NOT FULLY VERIFIED)"

    print(f"\nSTATUS: {status}\n")
    print("========================================")


def update_baseline(folder_path, baseline_path=BASELINE_FILE):
    """Manually replace the existing baseline after explicit user confirmation."""
    target_dir = validate_directory(folder_path)
    if target_dir is None:
        return

    print(
        "\nWARNING: Updating the baseline will replace the existing file integrity records."
    )
    if not get_confirmation("\nAre you sure you want to continue? (yes/no): "):
        print("\nBaseline update cancelled. Existing baseline was not modified.")
        return

    print(f"\nScanning directory: {target_dir}")
    file_hashes, unreadable_files = scan_directory(target_dir, baseline_path)

    if not save_baseline(file_hashes, baseline_path):
        return

    print(f"\nFiles processed: {len(file_hashes)}")
    if unreadable_files:
        print(f"Unreadable items: {len(unreadable_files)}")
        _print_unreadable_files(unreadable_files)
        print("\nBaseline updated with warnings (incomplete scan due to unreadable items).")
    else:
        print("\nBaseline updated successfully.")
