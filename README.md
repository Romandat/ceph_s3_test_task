# Ceph RGW S3 User and Bucket Automation

Scripts in this project automate basic user and bucket operations on a Ceph RGW cluster.

## Prerequisites
- A running Ceph cluster with RGW configured
- `radosgw-admin` available and configured on the host
- `awscli` installed and configured

---

## 1. User Provisioning

**Script:** `create_user.py`

### Usage
```bash
./create_user.py <username> <display_name> <email>
```

**What it does**
- Checks if the user exists
- Creates a new RGW user if not present
- Sets a 10 GB quota for the user
- Outputs the access and secret keys
- Stores the keys in `creds.json`

---

## 2. Bucket Setup

**Script:** `setup_bucket.py`

### Usage
```bash
./setup_bucket.py creds.json <bucket-name> <endpoint-url>
```

**What it does**
- Uses the provided credentials
- Creates a bucket
- Enables versioning
- Sets a lifecycle rule to delete old versions after 30 days
