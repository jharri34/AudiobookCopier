
# Audiobook Copier

A simple Python script to find all `.m4b` and `.m4a` files in a specified source directory, copy them to a destination directory, and print a report of the copied files, including their title and author.

## How to Use

### 1. Prerequisites

- Python 3.x

### 2. Installation

The script requires the `mutagen` library to read the metadata from the audio files. You can install it using pip:

```bash
pip install mutagen
```

### 3. Configuration

Open the `src/main.py` file and modify the following variables at the top of the file if needed:

- `SOURCE_DIR`: The directory where your audiobooks are currently located. (Default: `/mnt/d/Downloads/Audiobooks`)
- `DEST_DIR`: The directory where you want to copy the files. (Default: `/mnt/d/Downloads/m4b`)

### 4. Running the Script

Navigate to the project's root directory (`AudiobookCopier`) in your terminal and run the script:

```bash
python src/main.py
```

The script will create the destination directory if it doesn't exist, copy the files, and print a formatted table of the titles and authors of the audiobooks that were moved.
