from rich.console import Console
from rich.panel import Panel
from art import tprint
from colorama import init, Fore
import os
import shutil
from mutagen.mp4 import MP4
from rich.progress import Progress, BarColumn, TextColumn
import concurrent.futures

init(autoreset=True)
console = Console()

# --- Configuration ---
SOURCE_DIR = "/mnt/d/Downloads/Audiobooks"
DEST_DIR = "/mnt/d/Downloads/m4b"

# --- Helper Function ---
def process_single_file(source_path: str, dest_dir: str, progress, task_id) -> dict:
    """
    Processes a single audiobook file: extracts metadata and copies it.
    This function is designed to be run in a separate thread.
    """
    filename = os.path.basename(source_path)
    dest_path = os.path.join(dest_dir, filename)

    if os.path.exists(dest_path):
        progress.update(task_id, advance=1, description=f"[yellow]Skipped (exists): {os.path.splitext(filename)[0]}")
        return {"title": os.path.splitext(filename)[0], "author": "N/A", "filename": filename, "status": "skipped"}

    try:
        audio = MP4(source_path)
        title = audio.get("©nam", [None])[0]
        author = audio.get("©ART", [None])[0]

        if not title:
            title = os.path.splitext(filename)[0]
        if not author:
            author = "Unknown Author"

        progress.update(task_id, description=f"Copying: {title}")
        shutil.copy2(source_path, dest_path)
        progress.update(task_id, advance=1, description=f"[green]Copied: {title}")
        return {"title": title, "author": author, "filename": filename, "status": "success"}
    except Exception as e:
        progress.update(task_id, advance=1, description=f"[red]Error: {os.path.splitext(filename)[0]}")
        if not os.path.exists(dest_path):
            shutil.copy2(source_path, dest_path)
        return {
            "title": os.path.splitext(filename)[0],
            "author": "Metadata Error",
            "filename": filename,
            "status": "error",
            "message": str(e),
        }

# --- Main Script ---
def main():
    """
    Finds, copies, and reports on audiobooks concurrently.
    """
    tprint("Audiobook Copier", font="barcode")
    console.print(Panel("Starting Audiobook Copy Process", style="bold magenta"))

    os.makedirs(DEST_DIR, exist_ok=True)
    console.log(f"[green]Ensured destination directory exists: {DEST_DIR}")

    console.log(f"Scanning for audiobooks in: {SOURCE_DIR}...")
    audio_files = [
        os.path.join(root, filename)
        for root, _, files in os.walk(SOURCE_DIR)
        for filename in files
        if filename.lower().endswith((".m4b", ".m4a"))
    ]

    if not audio_files:
        console.log("[yellow]No .m4b or .m4a files were found in the source directory.")
        return

    console.log(f"Found {len(audio_files)} audiobooks to process.")

    moved_files = []

    with Progress(
        TextColumn("[bold blue]{task.description}", justify="right"),
        BarColumn(bar_width=None),
        "[progress.percentage]{task.percentage:>3.0f}%",
    ) as progress:
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = []
            for path in audio_files:
                task_id = progress.add_task("Starting...", total=1)
                future = executor.submit(process_single_file, path, DEST_DIR, progress, task_id)
                futures.append(future)

            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                moved_files.append(result)
                if result["status"] == "error":
                    console.log(f"{Fore.RED}Error processing {result['filename']}: {result['message']}")

    copied_files = [f for f in moved_files if f["status"] == "success"]
    skipped_files = [f for f in moved_files if f["status"] == "skipped"]
    console.print(
        Panel(
            f"[bold green]Finished copying {len(copied_files)} audiobooks! Skipped {len(skipped_files)}.",
            style="green",
        )
    )

    if moved_files:
        print("\n--- Audiobook Copy Report ---")
        print(f"Successfully copied {len(copied_files)} files to {DEST_DIR}\n")

        max_title = max(len(f["title"]) for f in moved_files) if moved_files else 5
        max_author = max(len(f["author"]) for f in moved_files) if moved_files else 6

        print(f"{'.'.ljust(max_title)} | {'.'.ljust(max_author)} | {'Status'.ljust(10)}")
        print(f"{'-' * max_title}-|-{'-' * max_author}-|-{'-' * 10}")

        for file_info in sorted(moved_files, key=lambda x: x["title"]):
            print(
                f"{file_info['title'].ljust(max_title)} | {file_info['author'].ljust(max_author)} | {file_info['status'].ljust(10)}"
            )
    else:
        console.log("[yellow]No audiobooks were copied.")


if __name__ == "__main__":
    main()
