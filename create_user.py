#!/usr/bin/env python3
import json
import sys
import re
import subprocess


if len(sys.argv) != 4:
    print("Usage: ./create_user.py <username> <display_name> <email>")
    sys.exit(1)

username = sys.argv[1]
display_name = sys.argv[2]
email = sys.argv[3]

def run_cmd(cmd: list):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

def create_user(username, display_name, email=None):
    
    u_info = run_cmd(["radosgw-admin", "user", "info", f"--uid={username}"])
    if u_info.returncode == 0:
        print(f"User '{username}' already exists.")
        sys.exit(0)
    else:
        u_crete = run_cmd(["radosgw-admin", "user", "create", 
                            f"--uid={username}", 
                            f'--display-name="{display_name}"', 
                            f"--email={email}"])   
        if u_crete.returncode != 0:
            print(f"Failed to create user '{username}'. Error: {u_crete.stderr}")
            sys.exit(1)
        print(f"User '{username}' created successfully.")
        data = json.loads(u_crete.stdout)
    return data


def is_bad_key(key: str) -> bool:
    # Disallow backslash or any whitespace/control character
    return bool(re.search(r'[\\\s]', key))

def regenerate_keys(username):
    out = run_cmd(["radosgw-admin", "key", "create", f"--uid={username}"])
    data = json.loads(out.stdout)
    return data["keys"][0]

if __name__ == "__main__":
    user_data = create_user(username, display_name, email)
    user_keys = user_data["keys"][0]

    if is_bad_key(user_keys['access_key']) or is_bad_key(user_keys['secret_key']):
        print("Regenerating clean keys...")
        user_keys = regenerate_keys(username)
        if is_bad_key(user_keys['access_key']) or is_bad_key(user_keys['secret_key']):
            print("Failed to generate clean keys.")
            sys.exit(1)

    set_quota = run_cmd(["radosgw-admin", "quota", "set", 
            "--quota-scope=user", 
            f"--uid={username}", 
            "--max-size=10G"])

    enable_quota = run_cmd("radosgw-admin", "quota", "enable", 
            "--quota-scope=user", 
            f"--uid={username}")

    print(f"Access Key: {user_keys['access_key']}")
    print(f"Secret Key: {user_keys['secret_key']}")
    
    with open("creds.json", "w") as f:
        json.dump(user_keys, f, indent=2)
                                                                                                                                