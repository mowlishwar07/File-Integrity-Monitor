"""Simple Tkinter graphical interface for the File Integrity Monitoring (FIM) system."""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

from fim import (
    BASELINE_FILE,
    compare_with_baseline,
    load_baseline,
    save_baseline,
    scan_directory,
    validate_directory,
)


class FIMApp:
    """Simple desktop UI for creating baselines, scanning, and updating baselines."""

    def __init__(self, root):
        self.root = root
        self.root.title("File Integrity Monitoring System")
        self.root.geometry("760x560")
        self.root.minsize(640, 460)
        self.root.configure(bg="#f4f6f9")

        self.folder_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready — select a folder to begin.")
        self.summary_var = tk.StringVar(
            value="Modified: 0   |   New: 0   |   Deleted: 0   |   Unreadable: 0"
        )

        self._build_ui()

    def _build_ui(self):
        """Construct all widgets and layout."""
        # Header
        header = tk.Frame(self.root, bg="#1f2937", padx=20, pady=14)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="File Integrity Monitoring System",
            font=("Segoe UI", 16, "bold"),
            fg="#ffffff",
            bg="#1f2937",
        ).pack(anchor=tk.W)

        tk.Label(
            header,
            text="Monitor files with SHA-256 cryptographic hashes",
            font=("Segoe UI", 9),
            fg="#cbd5e1",
            bg="#1f2937",
        ).pack(anchor=tk.W, pady=(2, 0))

        # Main container
        container = tk.Frame(self.root, bg="#f4f6f9", padx=20, pady=16)
        container.pack(fill=tk.BOTH, expand=True)

        # Folder selector card
        folder_frame = tk.LabelFrame(
            container,
            text=" Monitored Folder ",
            font=("Segoe UI", 9, "bold"),
            bg="#ffffff",
            fg="#374151",
            padx=12,
            pady=10,
            relief=tk.GROOVE,
        )
        folder_frame.pack(fill=tk.X)

        entry = tk.Entry(
            folder_frame,
            textvariable=self.folder_var,
            font=("Segoe UI", 10),
            relief=tk.SOLID,
            bd=1,
        )
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4, padx=(0, 8))

        tk.Button(
            folder_frame,
            text="Browse...",
            font=("Segoe UI", 9, "bold"),
            bg="#e5e7eb",
            fg="#111827",
            activebackground="#d1d5db",
            relief=tk.FLAT,
            padx=14,
            pady=5,
            cursor="hand2",
            command=self.browse_folder,
        ).pack(side=tk.RIGHT)

        # Action buttons
        btn_frame = tk.Frame(container, bg="#f4f6f9", pady=14)
        btn_frame.pack(fill=tk.X)

        tk.Button(
            btn_frame,
            text="Create Baseline",
            font=("Segoe UI", 10, "bold"),
            bg="#2563eb",
            fg="#ffffff",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=16,
            pady=7,
            cursor="hand2",
            command=self.create_baseline,
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            btn_frame,
            text="Scan for Changes",
            font=("Segoe UI", 10, "bold"),
            bg="#059669",
            fg="#ffffff",
            activebackground="#047857",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=16,
            pady=7,
            cursor="hand2",
            command=self.scan_changes,
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            btn_frame,
            text="Update Baseline",
            font=("Segoe UI", 10, "bold"),
            bg="#d97706",
            fg="#ffffff",
            activebackground="#b45309",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=16,
            pady=7,
            cursor="hand2",
            command=self.update_baseline,
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            btn_frame,
            text="Clear",
            font=("Segoe UI", 10),
            bg="#e5e7eb",
            fg="#374151",
            activebackground="#d1d5db",
            relief=tk.FLAT,
            padx=14,
            pady=7,
            cursor="hand2",
            command=self.clear_output,
        ).pack(side=tk.RIGHT)

        # Status bar
        status_frame = tk.Frame(
            container,
            bg="#ffffff",
            padx=12,
            pady=8,
            highlightbackground="#d1d5db",
            highlightthickness=1,
        )
        status_frame.pack(fill=tk.X, pady=(0, 10))

        self.status_label = tk.Label(
            status_frame,
            textvariable=self.status_var,
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#374151",
        )
        self.status_label.pack(anchor=tk.W)

        tk.Label(
            status_frame,
            textvariable=self.summary_var,
            font=("Segoe UI", 9),
            bg="#ffffff",
            fg="#6b7280",
        ).pack(anchor=tk.W, pady=(2, 0))

        # Results output box
        output_frame = tk.LabelFrame(
            container,
            text=" Results ",
            font=("Segoe UI", 9, "bold"),
            bg="#ffffff",
            fg="#374151",
            padx=8,
            pady=8,
            relief=tk.GROOVE,
        )
        output_frame.pack(fill=tk.BOTH, expand=True)

        self.output = scrolledtext.ScrolledText(
            output_frame,
            font=("Consolas", 10),
            bg="#ffffff",
            fg="#111827",
            relief=tk.FLAT,
            wrap=tk.WORD,
            state=tk.DISABLED,
        )
        self.output.pack(fill=tk.BOTH, expand=True)

        # Color tags for clear alerts
        self.output.tag_configure("modified", foreground="#b45309", font=("Consolas", 10, "bold"))
        self.output.tag_configure("new", foreground="#2563eb", font=("Consolas", 10, "bold"))
        self.output.tag_configure("deleted", foreground="#dc2626", font=("Consolas", 10, "bold"))
        self.output.tag_configure("unreadable", foreground="#7c3aed", font=("Consolas", 10, "bold"))
        self.output.tag_configure("ok", foreground="#059669", font=("Consolas", 10, "bold"))
        self.output.tag_configure("error", foreground="#dc2626", font=("Consolas", 10, "bold"))
        self.output.tag_configure("heading", foreground="#1f2937", font=("Consolas", 10, "bold"))

    def browse_folder(self):
        """Open a folder selection dialog."""
        selected = filedialog.askdirectory(title="Select Folder to Monitor")
        if selected:
            self.folder_var.set(selected)

    def _get_valid_folder(self):
        """Validate the selected folder path and show a popup if invalid."""
        raw_path = self.folder_var.get().strip()
        if not raw_path:
            messagebox.showwarning("Missing Folder", "Please select or enter a folder path first.")
            return None

        target_dir = validate_directory(raw_path)
        if target_dir is None:
            messagebox.showerror(
                "Invalid Folder",
                f"The selected path does not exist or is not a valid directory:\n{raw_path}",
            )
            return None
        return target_dir

    def _set_output(self, lines):
        """Replace the results text widget contents with (text, tag) pairs."""
        self.output.configure(state=tk.NORMAL)
        self.output.delete("1.0", tk.END)
        for text, tag in lines:
            if tag:
                self.output.insert(tk.END, text + "\n", tag)
            else:
                self.output.insert(tk.END, text + "\n")
        self.output.configure(state=tk.DISABLED)

    def _set_status(self, text, color="#374151"):
        """Update the status message and color."""
        self.status_var.set(text)
        self.status_label.configure(fg=color)

    def _set_summary(self, modified=0, new=0, deleted=0, unreadable=0):
        """Update the summary counts bar."""
        self.summary_var.set(
            f"Modified: {modified}   |   New: {new}   |   "
            f"Deleted: {deleted}   |   Unreadable: {unreadable}"
        )

    def clear_output(self):
        """Clear results and reset status."""
        self._set_output([])
        self._set_status("Ready — select a folder to begin.", "#374151")
        self._set_summary()

    def create_baseline(self):
        """Create a baseline for the selected folder."""
        target_dir = self._get_valid_folder()
        if target_dir is None:
            return

        baseline_path = Path(BASELINE_FILE)
        if baseline_path.exists():
            existing_data, error = load_baseline(BASELINE_FILE)
            if error is not None or existing_data:
                confirmed = messagebox.askyesno(
                    "Replace Existing Baseline?",
                    "WARNING: An existing baseline file was found.\n"
                    "Creating a new baseline will replace it.\n\n"
                    "Are you sure you want to continue?",
                )
                if not confirmed:
                    self._set_status("Baseline creation cancelled.", "#6b7280")
                    return

        self._save_new_baseline(target_dir, action_label="created")

    def update_baseline(self):
        """Manually update the baseline after explicit confirmation."""
        target_dir = self._get_valid_folder()
        if target_dir is None:
            return

        confirmed = messagebox.askyesno(
            "Confirm Baseline Update",
            "WARNING: Updating the baseline will replace the existing "
            "file integrity records.\n\n"
            "Are you sure you want to continue?",
        )
        if not confirmed:
            self._set_status("Baseline update cancelled.", "#6b7280")
            return

        self._save_new_baseline(target_dir, action_label="updated")

    def _save_new_baseline(self, target_dir, action_label):
        """Scan target_dir and persist a new baseline to baseline.json."""
        file_hashes, unreadable_files = scan_directory(target_dir, BASELINE_FILE)
        if not save_baseline(file_hashes, BASELINE_FILE):
            self._set_status("ERROR: Failed to save baseline.json.", "#dc2626")
            self._set_output([("[ERROR] Could not write to baseline.json.", "error")])
            return

        lines = [
            (f"Folder : {target_dir}", "heading"),
            (f"Baseline file : {BASELINE_FILE}", None),
            (f"Files processed : {len(file_hashes)}", None),
            ("", None),
        ]

        if unreadable_files:
            self._set_status(
                f"Baseline {action_label} with warnings (incomplete scan).",
                "#b45309",
            )
            lines.append(("Unreadable items:", "unreadable"))
            for rel_path in sorted(unreadable_files):
                lines.append(
                    (f"  [UNREADABLE] {rel_path} ({unreadable_files[rel_path]})", "unreadable")
                )
        else:
            self._set_status(f"Baseline {action_label} successfully.", "#059669")
            lines.append((f"Baseline {action_label} successfully.", "ok"))

        self._set_summary(unreadable=len(unreadable_files))
        self._set_output(lines)

    def scan_changes(self):
        """Scan the selected folder and compare against baseline.json."""
        target_dir = self._get_valid_folder()
        if target_dir is None:
            return

        baseline, error = load_baseline(BASELINE_FILE)
        if error is not None:
            self._set_status("ERROR: Could not load baseline.", "#dc2626")
            self._set_summary()
            self._set_output([(f"[ERROR] {error}", "error")])
            return

        if not baseline:
            self._set_status("Baseline is empty — create a baseline first.", "#b45309")
            self._set_summary()
            self._set_output(
                [("[WARNING] The baseline is empty. Please create a baseline first.", "modified")]
            )
            return

        current_hashes, unreadable_files = scan_directory(target_dir, BASELINE_FILE)
        results = compare_with_baseline(baseline, current_hashes, unreadable_files)

        modified = results["modified"]
        new_files = results["new"]
        deleted = results["deleted"]
        has_changes = bool(modified or new_files or deleted)
        is_incomplete = bool(unreadable_files)

        self._set_summary(
            modified=len(modified),
            new=len(new_files),
            deleted=len(deleted),
            unreadable=len(unreadable_files),
        )

        lines = [(f"Scanned Folder: {target_dir}", "heading"), ("", None)]

        if not has_changes and not is_incomplete:
            self._set_status("NO CHANGES DETECTED. FILE INTEGRITY VERIFIED.", "#059669")
            lines.append(("NO CHANGES DETECTED.", "ok"))
            lines.append(("FILE INTEGRITY VERIFIED.", "ok"))
            self._set_output(lines)
            return

        for rel_path in modified:
            lines.append((f"[MODIFIED]   {rel_path}", "modified"))

        for rel_path in new_files:
            lines.append((f"[NEW FILE]   {rel_path}", "new"))

        for rel_path in deleted:
            lines.append((f"[DELETED]    {rel_path}", "deleted"))

        for rel_path in sorted(unreadable_files):
            lines.append(
                (f"[UNREADABLE] {rel_path} ({unreadable_files[rel_path]})", "unreadable")
            )

        if has_changes and is_incomplete:
            self._set_status("STATUS: CHANGES DETECTED (SCAN INCOMPLETE)", "#dc2626")
        elif has_changes:
            self._set_status("STATUS: CHANGES DETECTED", "#dc2626")
        else:
            self._set_status(
                "STATUS: SCAN INCOMPLETE (FILE INTEGRITY NOT FULLY VERIFIED)",
                "#b45309",
            )

        self._set_output(lines)


def main():
    """Launch the FIM graphical interface."""
    root = tk.Tk()
    FIMApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
