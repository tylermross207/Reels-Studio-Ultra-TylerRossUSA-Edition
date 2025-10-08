#!/usr/bin/env python3
# Reels Studio Ultra Restore Script

import os, json, requests, zipfile, tempfile

config_file = ".config/restore.json"
if os.path.exists(config_file):
    with open(config_file) as f:
        config = json.load(f)
    backup_url = config.get("backup_url")
    if backup_url:
        print("Downloading backup...")
        response = requests.get(backup_url)
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp:
            tmp.write(response.content)
            tmp_path = tmp.name
        print("Extracting...")
        with zipfile.ZipFile(tmp_path, 'r') as zip_ref:
            zip_ref.extractall(".")
        os.unlink(tmp_path)
        print("Restored! Run the launcher.")
    else:
        print("No backup URL set in .config/restore.json")
else:
    print("Config file not found. Set backup_url in .config/restore.json")
