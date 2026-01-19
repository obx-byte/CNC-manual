import os
import subprocess
import time
from datetime import datetime


def run_smb_command(smb_details, command, working_dir=None):
    full_cmd = (
        f'smbclient "//{smb_details["server_ip"]}/{smb_details["share_name"]}" '
        f'-U "{smb_details["username"]}%{smb_details["password"]}" '
        f"-m SMB2 "
        f'-c "{command}"'
    )

    print("🔧 SMB CMD:", full_cmd)

    return subprocess.run(
        full_cmd,
        shell=True,
        capture_output=True,
        text=True,
        cwd=working_dir,
    )


def list_folders(smb_details):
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

    print("STDOUT:\n", result.stdout)
    print("STDERR:\n", result.stderr)

    if result.returncode != 0:
        print("❌ SMB CONNECTION FAILED")
        return []

    folders = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if not line or line.startswith("."):
            continue

        if " D " in line:  # directory
            folder_name = line.split()[0]
            if folder_name not in ["Process", "Process Files"]:
                folders.append(folder_name)

    return folders


def download_excel_files(smb_details, folder_name, local_dir="/tmp"):
    """Download all Excel files from a folder via smbclient into local_dir."""
    os.makedirs(local_dir, exist_ok=True)

    # Snapshot file timestamps before download
    before_snapshot = {
        f: os.path.getmtime(os.path.join(local_dir, f)) for f in os.listdir(local_dir)
    }

    # Run smbclient to download files
    command = f'cd "{folder_name}"; prompt OFF; lowercase; mget *.xls*'
    result = run_smb_command(smb_details, command, working_dir=local_dir)

    print(f"📄 smbclient stdout for {folder_name}:\n{result.stdout}")
    print(f"⚠️ smbclient stderr for {folder_name}:\n{result.stderr}")

    time.sleep(1)

    downloaded_files = []
    for f in os.listdir(local_dir):
        fpath = os.path.join(local_dir, f)
        if f.lower().endswith((".xls", ".xlsx", ".xlsm", ".xlsb")):
            prev_time = before_snapshot.get(f)
            if prev_time is None or os.path.getmtime(fpath) > prev_time:
                downloaded_files.append(fpath)
                print(f"✅ Confirmed downloaded: {f}")

    print(f"✅ Total files downloaded from {folder_name}: {len(downloaded_files)}")
    return downloaded_files


def create_date_folder(smb_details, base_folder, folder_name):
    # REMOVE LEADING SLASH
    if base_folder.startswith("/"):
        base_folder = base_folder[1:]

    now = datetime.now()
    year = now.strftime("%Y")
    month = now.strftime("%B")
    day = now.strftime("%d")

    structured_folder_path = f"{base_folder}/{folder_name}/{year}/{month}/{day}"

    folders_to_create = [
        base_folder,
        f"{base_folder}/{folder_name}",
        f"{base_folder}/{folder_name}/{year}",
        f"{base_folder}/{folder_name}/{year}/{month}",
        structured_folder_path,
    ]

    for f in folders_to_create:
        run_smb_command(smb_details, f'mkdir "{f}"')

    return structured_folder_path


def move_file(smb_details, src_folder, file_name, dest_folder, tmp_dir="/tmp"):
    """Move a single file from src_folder to dest_folder on SMB share."""
    tmp_path = os.path.join(tmp_dir, file_name)
    download_cmd = f'cd "{src_folder}"; lcd "{tmp_dir}"; get "{file_name}"'
    run_smb_command(smb_details, download_cmd)
    upload_cmd = f'cd "{dest_folder}"; lcd "{tmp_dir}"; put "{file_name}"'
    run_smb_command(smb_details, upload_cmd)

    delete_file(smb_details, src_folder, file_name)

    if os.path.exists(tmp_path):
        os.remove(tmp_path)

    print(f"Moved {file_name} from {src_folder} to {dest_folder}")
    # command = f'move "{src_folder}/{file_name}" "{dest_folder}/{file_name}"'


def delete_file(smb_details, folder_name, file_name):
    """Delete a file from SMB share."""
    command = f'del "{folder_name}/{file_name}"'
    run_smb_command(smb_details, command)
