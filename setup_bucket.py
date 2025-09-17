#!/usr/bin/env python3
import json
import sys
import os
import subprocess

def run_cmd(cmd: list):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def main():
    if len(sys.argv) != 4:
        print("Usage: ./setup_bucket.py <creds.json> <bucket-name> <endpoint-url>")
        sys.exit(1)

    creds_file = sys.argv[1]
    bucket = sys.argv[2]
    endpoint = sys.argv[3]

    try:
        with open(creds_file) as f:
            user_keys = json.load(f)
            access_key = user_keys["access_key"]
            secret_key = user_keys["secret_key"]
    except Exception as e:
        print(f"Failed to load credentials from {creds_file}: {e}")
        sys.exit(1)

    os.environ["AWS_ACCESS_KEY_ID"] = access_key
    os.environ["AWS_SECRET_ACCESS_KEY"] = secret_key

    print(f"Creating bucket '{bucket}'...")
    c_result = run_cmd([
        "aws", "s3api", "create-bucket",
        "--bucket", bucket,
        "--endpoint-url", endpoint
    ])
    if c_result.returncode != 0:
        print(f"Failed to create bucket: {c_result.stderr}")
        sys.exit(1)

    print("Enabling versioning...")
    v_result = run_cmd([
        "aws", "s3api", "put-bucket-versioning",
        "--bucket", bucket,
        "--versioning-configuration", "Status=Enabled",
        "--endpoint-url", endpoint
    ])
    if v_result.returncode != 0:
        print(f"Failed to enable versioning: {v_result.stderr}")
        sys.exit(1)

    
    lifecycle = {
        "Rules": [{
            "ID": "DeleteOldVersions",
            "Status": "Enabled",
            "NoncurrentVersionExpiration": {"NoncurrentDays": 30},
            "Filter": {}
        }]
    }

    with open("lifecycle.json", "w") as f:
        json.dump(lifecycle, f, indent=2)
    
    result = run_cmd([
        "aws", "s3api", "put-bucket-lifecycle-configuration",
        "--bucket", bucket,
        "--lifecycle-configuration", f"file://lifecycle.json",
        "--endpoint-url", endpoint])
    if result.returncode != 0:
        print(f"Failed to set lifecycle: {result.stderr}")
        sys.exit(1)

    print("Bucket setup complete.")

if __name__ == "__main__":
    main()
