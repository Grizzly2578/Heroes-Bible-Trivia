import os

def count_lines_in_cogs(folder_path):
    total_lines = 0
    for root, _, files in os.walk(folder_path):
        for file in files:
            if file.endswith(".py"):  # Only count Python files
                file_path = os.path.join(root, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    total_lines += len(lines)
                    print(f"{file}: {len(lines)} lines")  # Optional: Print lines per file
    return total_lines

# Path to the cogs folder
cogs_folder = "cogs"  # Adjust this path if necessary
total_lines = count_lines_in_cogs(cogs_folder)
print(f"Total lines of code in the cogs folder: {total_lines}")