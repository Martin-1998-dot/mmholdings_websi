import os

# Folder to check
folder = os.path.expanduser("~/mmholdings/static/images")

# List all files in the folder
print("Files in static/images:")
for f in os.listdir(folder):
    print("-", f)
