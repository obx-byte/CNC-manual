import os
import subprocess
import traceback
from datetime import da


def list_smb_folders(smb_details):
    """List top-level folders in the SMB share using smbclient."""
    cmd = [
        "smbclient",
        f"//{smb_details['server_ip']}/{smb_details['share_name']}",
        f"-U{smb_details['username']}%{smb_details['password']}",
        "-m",
        "SMB2",
        "-c",
        "ls",
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    folders = []

    if result.returncode != 0:
        print("❌ Failed to list folders:", result.stderr)
        return []

    for line in result.stdout.splitlines():
        line = line.strip()
        if not line or line.endswith("..") or line.endswith("."):
            continue
        if line.endswith("/"):
            folder_name = line.split()[-1].rstrip("/")
            folders.append(folder_name)
            print(f"📂 Found folder: {folder_name}")
    return folders


def download_excel_files(smb_details, folder_name, local_dir="/tmp"):
    """Download all Excel files from a folder using smbclient."""
    os.makedirs(local_dir, exist_ok=True)

    cmd = [
        "smbclient",
        f"//{smb_details['server_ip']}/{smb_details['share_name']}",
        f"-U{smb_details['username']}%{smb_details['password']}",
        "-m",
        "SMB2",
        "-c",
        f'cd "{folder_name}"; mget *.xls*',
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"❌ Failed to download files from {folder_name}: {result.stderr}")
        return []

    # Extract filenames from stdout for logging
    downloaded_files = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if line.startswith("getting file"):
            fname = line.split('"')[1]  # smbclient output: getting file "filename"
            downloaded_files.append(fname)
            print(f"✅ Downloaded: {fname}")

    return downloaded_files


def move_files_to_date_folder(
    smb_details, folder_name, files, smb_base="/Processed Files"
):
    """Move downloaded files to date-based folder on SMB share."""
    now = datetime.now()
    date_path = f"{smb_base}/{folder_name}/{now.year}/{now.strftime('%B')}/{now.day}"

    # create folders if not exist
    folders_to_create = [
        f"{smb_base}",
        f"{smb_base}/{folder_name}",
        f"{smb_base}/{folder_name}/{now.year}",
        f"{smb_base}/{folder_name}/{now.year}/{now.strftime('%B')}",
        date_path,
    ]

    for folder in folders_to_create:
        cmd = [
            "smbclient",
            f"//{smb_details['server_ip']}/{smb_details['share_name']}",
            f"-U{smb_details['username']}%{smb_details['password']}",
            "-m",
            "SMB2",
            "-c",
            f'mkdir "{folder}"',
        ]
        subprocess.run(
            cmd, capture_output=True, text=True
        )  # ignore errors if already exists

    # move each file
    for f in files:
        cmd = [
            "smbclient",
            f"//{smb_details['server_ip']}/{smb_details['share_name']}",
            f"-U{smb_details['username']}%{smb_details['password']}",
            "-m",
            "SMB2",
            "-c",
            f'move "{folder_name}/{f}" "{date_path}/{f}"',
        ]
        subprocess.run(cmd, capture_output=True, text=True)
        print(f"📁 Moved {f} to {date_path}")
