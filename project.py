
import argparse
from pathlib import Path
from zipfile import ZipFile
from pprint import pprint
import re
import sys
import hashlib
import warnings

CATEGORIES = {
        "Documents": [".pdf", ".docx", ".doc", ".epub", ".azw", ".azw3", ".mobi", ".iba", ".xlsx", ".xls", ".txt", ".odt", ".pptx", ".rtf", ".csv"],
        "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".raw", ".ai", ".psd", ".tiff", ".cr2"],
        "Video": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".mpeg"],
        "Audio": [".mp3", ".wav", ".flac", ".aac", ".m4a", ".ogg"],
        "Executables": [".exe", ".msi", ".app", ".dmg", ".apk", ".bat", ".sh", ".jar"],
        "Code": [".py", ".html", ".css", ".js", ".json", ".xml", ".cpp", ".java", ".php"],
        "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".sitx", ".iso"],
        "System": [".sys", ".dll", ".ini", ".cfg", ".inf", ".reg", ".cur", ".lnk"],
        "Database": [".sql", ".db", ".sqlite", ".mdb", ".accdb", ".dat"],
        "Fonts": [".ttf", ".otf", ".woff", ".woff2", ".eot"],
        "Others": [],
        "No Extension": ["no_extension"]
    }

def main():
    parser = argparse.ArgumentParser(description="Analyzer and Archiver for Extensions")
    parser.add_argument("path", type=valid_path, help="path or file name")
    args = parser.parse_args()
    
    show_report(args.path)

def valid_path(path_str):
    path = Path(path_str).resolve()
    if path.is_dir():
        return path
    elif path.is_file():
        return path
    else:
        raise argparse.ArgumentTypeError("file not found")

def extension(file):
    key = file.suffix.lower()
    if not key:
        key = "no_extension"
    return key

def scan_folder(path):
    file_extension = {}
    file_names = set()
    for file in path.rglob("*"):
        if file.is_file() and not file.is_symlink():
            try:
                if getattr(file.stat(), "st_file_attributes", 0) & 0x400:
                    continue
                with open(file, "rb") as f:
                    digest = hashlib.file_digest(f, "sha256")
            except (PermissionError, OSError):
                continue
            file_hash = digest.hexdigest()
            if file_hash not in file_names:
                file_names.add(file_hash)
                key = extension(file)
                if key not in file_extension:
                    file_extension[key] = {
                        "count": 1,"bytes": file.stat().st_size,"path": [(file.name, file)]}
                else:
                    file_extension[key]["count"] += 1
                    file_extension[key]["bytes"] += file.stat().st_size
                    file_extension[key]["path"].append((file.name, file))
    return file_extension

def scan_file(path):
    file_extension = {}
    key = extension(path)
    file_extension[key] = {
        "count": 1,"bytes": path.stat().st_size,"path": [(path.name, path)]}
    return file_extension

def show_report(path):
    if path.is_dir():
        print("Scanning folder, please wait... The program is running.")
        file_extension = scan_folder(path)
    else:
        file_extension = scan_file(path)
        
    if not file_extension:
        print("\nEmpty Folder\n")
        
        return
        
    invert = {}
    for category, extensions_list in CATEGORIES.items():
        for ext in extensions_list:
            invert[ext] = category
            
    report = {}
    for ext, value in file_extension.items():
        report.setdefault(invert.get(ext, "Others"), {}).setdefault(
            ext, {"count": value["count"], "MB": round(value["bytes"] / 1048576, 2)})
    print()
    pprint(report, indent=4, width=90, compact=True, sort_dicts=True)
    
    while True:
        ask = input("\nIf you want to continue, type: YES or NO ").strip().lower()
        if ask == "yes":
            choice, decoder = choice_file(report)
            selected_files = get_build_zip(choice, decoder, report, file_extension)
            print("\nCreating archive, please wait...") 
            create_archive(selected_files)
            break
        elif ask == "no":
            print("\nProgram terminated\n")
            break
        else:
            print("\nInvalid input, only YES or NO are allowed")

def choice_file(report):
    print("\nLetter includes all extensions in the category.\n"
          "Letter/number selects individual extensions.\n")
    assignment = {}
    decoder = {}
    for index, category in enumerate(report):
        letters = chr(65 + index)
        join_extension = category
        decoder[letters] = (category, None)
        for sub_index, (key, value) in enumerate(report[category].items(), start=1):
            ext = key
            alphanum = letters + str(sub_index)
            join_extension = join_extension + " " + alphanum + "" + ext
            decoder[alphanum] = (category, ext)
        assignment[letters] = join_extension
    for cat, ext in assignment.items():
        print(f"{cat} {ext}")
        
    while True:
        choice=input("\nMake your choice ").split()
        valid=valid_input(choice,decoder) 
        if valid == False:  
            print("Invalid Format")
        elif valid is None:
            sys.exit("\nProgram terminated\n")
        else:
            return choice, decoder
    
def valid_input(choice,decoder):
    if not choice:
        return None
    for alphanum in choice:
        if not re.search(r"^[A-Z](\d+)?$", alphanum) or  alphanum not in decoder:
            return False
    return True
      
def get_build_zip(choice, decoder, report, file_extension):
    build_zip = {}
    for alphanum in choice:
        category, ext = decoder.get(alphanum)
        if category not in build_zip:
            build_zip[category] = []
        if ext is None:
            for e in report[category]:
                if e in file_extension:
                    build_zip[category].extend(file_extension[e]["path"])
        else:
            if ext in file_extension:
                build_zip[category].extend(file_extension[ext]["path"])
    return build_zip

def create_archive(selected_files, destination ="archive.zip" ):
    warnings.filterwarnings("ignore", message="Duplicate name:", category=UserWarning)
    with ZipFile(destination, 'w') as zip_file:
        for category, name_path in selected_files.items():
            for name, path in name_path:
                zip_file.write(path, arcname=name)
    print("\narchive.zip Created Successfully\n")
    
if __name__ == "__main__":
    main()