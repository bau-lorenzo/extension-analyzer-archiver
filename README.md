# Analyzer and Archiver for Extensions
#### Video Demo: https://youtu.be/IqWZJVM_J6g
#### Official Certificate: https://cs50.harvard.edu/certificates/74318949-a700-4cfb-af45-60865f7587a9
#### Description:

This project is a lightweight, fast, and practical command-line tool written in Python to see what is inside folders, check the amount of data present, and create targeted backups.

As a beginner who started learning Python from scratch, my goal was to build something practical using just the data present on my own PC and the tools I already had on hand. I designed this program to work strictly in read-only mode on the source folders, so the user can safely analyze directories and extract specific files without ever altering, moving, or deleting the original data.

### How It Works

The program runs in two main steps:
1. **Quick Folder Inspection:** First, it scans the target folder (including its subfolders) and shows a summary in the terminal, grouping the most common extensions into clear categories, counting how many files belong to each type, and displaying their total size in MB to give an immediate idea of how much data is present.
2. **Choosing What to Save:** After viewing the summary, the user enters the second and most important phase of the program: choosing whether to create a `.zip` archive containing **only a single extension** (for example, `.pdf`), **an entire category** (such as Documents or Images), or **any mix of both**, or simply exit after the inspection.

### Design Choices

To make the archiving process clean, reliable, and easy to maintain, I made a few specific choices:
- **No Subfolders in the Archive:** When creating the `.zip` archive, the original folder structure is not kept. All selected files are placed directly inside the archive so the user gets a single, clean folder of files without having to look through many subfolders.
- **Removing Duplicates (`hashlib`):** Before adding files to the archive, the program compares their content using `hashlib`. Exact copies are automatically skipped, so the final archive contains only unique files.
- **Files with the Same Name (`warnings`):** Because files from different subfolders are placed together, two different files can have the same name (for example, two different `notes.txt` files). I used Python's `warnings` module to handle these cases safely without losing any file.
- **Treating `.zip` Files Like Any Other File:** At first, I tried to make the program look inside existing `.zip` files as well. However, handling that while creating a new archive caused too many problems, so I chose a cleaner approach: the program now simply counts and treats `.zip` files just like any other single file.

### Functions (`project.py`)

- `main()`: Uses `argparse` to read the path entered in the terminal and starts the program.
- `valid_path()`: Checks that the given path exists and is either a folder or a single file.
- `extension()`: Gets the lowercase file extension (or labels it `"no_extension"` if missing).
- `scan_folder()`: Checks all files inside a folder and its subfolders, skips exact copies using `hashlib`, and saves file counts, sizes, and paths.
- `scan_file()`: Collects the same extension, size, and path details when a single file is given instead of a folder.
- `show_report()`: Groups extensions into categories (using the `CATEGORIES` dictionary), converts sizes to MB, prints the summary, and asks the user if they want to create an archive.
- `choice_file()`: Assigns letters to categories (e.g., `A`, `B`) and letter-number codes to single extensions (e.g., `A1`, `A2`), then asks the user what to save.
- `valid_input()`: Checks with regular expressions (`re`) that the user's chosen codes are written correctly and exist in the list.
- `get_build_zip()`: Gathers the paths of all files matching the user's choice.
- `create_archive()`: Creates `archive.zip` with the selected files and uses `warnings` to ignore duplicate name alerts when different files share the same name.

### Testing (`test_project.py`)

- `test_extension()`: Checks that file extensions (like `.pdf` or `.mp3`) are detected correctly, and returns `"no_extension"` if missing.
- `test_valid_input()`: Checks that valid codes (like `B` or `B1`) are accepted and invalid ones are rejected.
- `test_create_archive()`: Tests that `create_archive()` builds the `.zip` file using a temporary text file.
- `test_valid_path()`: Checks that real files and folders work, while missing paths raise an error.

### Project Files & How to Run

- **`sample_folder/`**: A small, ready-to-use folder with sample files of different types so anyone evaluating the project can test it right away.
- **`requirements.txt`**: Lists external libraries (`project.py` uses only Python's built-in modules, while `pytest` is used for testing).

1. Run the program by passing a folder (or a single file) in the terminal: `python project.py sample_files`
2. Read the summary shown on screen, then type `YES` to create an archive (or `NO` to exit).
3. Type one or more codes shown in the list (for example, `A` for an entire category, or `A1 B2` for specific extensions) and press Enter to create `archive.zip`.
