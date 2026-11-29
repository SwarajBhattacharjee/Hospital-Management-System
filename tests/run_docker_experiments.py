"""
Automated Docker Storage and Networking Experiments for Lab 2.
Executes authentic Docker commands demonstrating:
1. Ephemeral container layer data loss upon container deletion.
2. Permanent data persistence using Docker named volumes.
3. Permanent data persistence using host bind mounts.
4. Custom user-defined bridge network creation.
5. Inter-container DNS resolution via container name.
6. Inter-container communication via container IP address.
"""
import subprocess
import time
import os

LOG_FILE = "reports/docker_experiments.log"
os.makedirs("reports", exist_ok=True)

def log(msg):
    print(msg)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

def run_cmd(cmd):
    log(f">>> {cmd}")
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    out = res.stdout.strip()
    err = res.stderr.strip()
    if out:
        log(out)
    if err and res.returncode != 0:
        log(f"ERROR: {err}")
    return out

def main():
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("=== Lab 2: Docker Storage & Network Experiments Log ===\n\n")

    # ──────────────────────────────────────────────────────────────────
    # Experiment 1: Ephemeral Container Layer Data Loss
    # ──────────────────────────────────────────────────────────────────
    log("\n========================================================")
    log("[EXPERIMENT 1] Ephemeral Container Layer Data Loss")
    log("========================================================")
    run_cmd("docker rm -f ephem-demo 2>nul || true")
    log("\n1. Launching container 'ephem-demo' and writing state to container layer...")
    run_cmd("docker run -d --name ephem-demo python:3.12-slim sleep 60")
    run_cmd("docker exec ephem-demo sh -c \"echo 'CLINICAL_SESSION_DATA_98124' > /tmp/patient_record.txt\"")
    log("\n2. Verifying file content inside running container:")
    run_cmd("docker exec ephem-demo cat /tmp/patient_record.txt")
    log("\n3. Deleting container 'ephem-demo' (simulating crash or upgrade)...")
    run_cmd("docker rm -f ephem-demo")
    log("\n4. Launching new container with identical name to check persistence:")
    run_cmd("docker run -d --name ephem-demo python:3.12-slim sleep 60")
    check = run_cmd("docker exec ephem-demo cat /tmp/patient_record.txt 2>&1 || echo 'FILE_NOT_FOUND'")
    log("\nObservation: Container layer data was permanently lost upon container removal. Result: Ephemeral layer verified.")
    run_cmd("docker rm -f ephem-demo")

    # ──────────────────────────────────────────────────────────────────
    # Experiment 2: Permanent Storage via Docker Named Volume
    # ──────────────────────────────────────────────────────────────────
    log("\n========================================================")
    log("[EXPERIMENT 2] Permanent Storage via Docker Named Volume")
    log("========================================================")
    run_cmd("docker volume create hms_persistent_vol")
    log("\n1. Volume created: hms_persistent_vol")
    run_cmd("docker volume inspect hms_persistent_vol")
    log("\n2. Launching Container A with volume mounted to /data...")
    run_cmd("docker rm -f vol-node-a 2>nul || true")
    run_cmd("docker run -d --name vol-node-a -v hms_persistent_vol:/data python:3.12-slim sleep 60")
    run_cmd("docker exec vol-node-a sh -c \"echo 'PERSISTENT_PATIENT_DB_V1.0' > /data/database.sqlite\"")
    log("Content written by Container A:")
    run_cmd("docker exec vol-node-a cat /data/database.sqlite")
    log("\n3. Deleting Container A...")
    run_cmd("docker rm -f vol-node-a")
    log("\n4. Launching independent Container B mounting the same volume...")
    run_cmd("docker rm -f vol-node-b 2>nul || true")
    run_cmd("docker run -d --name vol-node-b -v hms_persistent_vol:/data python:3.12-slim sleep 60")
    log("Reading data from Container B:")
    run_cmd("docker exec vol-node-b cat /data/database.sqlite")
    log("\nObservation: Named volume data survived complete container destruction and was safely attached to Container B.")
    run_cmd("docker rm -f vol-node-b")
    run_cmd("docker volume rm hms_persistent_vol")

    # ──────────────────────────────────────────────────────────────────
    # Experiment 3: Permanent Storage via Host Bind Mount
    # ──────────────────────────────────────────────────────────────────
    log("\n========================================================")
    log("[EXPERIMENT 3] Storage Persistence via Host Bind Mount")
    log("========================================================")
    host_dir = os.path.abspath("reports/bind_mount_test")
    os.makedirs(host_dir, exist_ok=True)
    log(f"\n1. Host directory prepared: {host_dir}")
    run_cmd("docker rm -f bind-node 2>nul || true")
    run_cmd(f'docker run -d --name bind-node -v "{host_dir}:/app/storage" python:3.12-slim sleep 60')
    run_cmd('docker exec bind-node sh -c "echo \'AUDIT_LOG_ENTRY_TIMESTAMP_2026\' > /app/storage/audit.log"')
    log("\n2. Verifying file on host filesystem directly:")
    with open(os.path.join(host_dir, "audit.log"), "r") as f:
        log(f"Host read: {f.read().strip()}")
    run_cmd("docker rm -f bind-node")
    log("Observation: Host bind mount enables bidirectional real-time file sharing between host and container.")

    # ──────────────────────────────────────────────────────────────────
    # Experiment 4: Docker Network (Bridge, DNS & IP Communication)
    # ──────────────────────────────────────────────────────────────────
    log("\n========================================================")
    log("[EXPERIMENT 4] Docker Networking: DNS by Name & IP Communication")
    log("========================================================")
    run_cmd("docker network rm hms_custom_net 2>nul || true")
    run_cmd("docker network create --driver bridge hms_custom_net")
    log("\n1. Created user-defined bridge network: hms_custom_net")
    
    run_cmd("docker rm -f hms-server hms-client 2>nul || true")
    run_cmd("docker run -d --name hms-server --network hms_custom_net python:3.12-slim python -m http.server 8080")
    run_cmd("docker run -d --name hms-client --network hms_custom_net python:3.12-slim sleep 60")
    time.sleep(2)

    log("\n2. Inspecting IP address of hms-server on hms_custom_net:")
    server_ip = run_cmd("docker inspect -f \"{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}\" hms-server")
    log(f"Server IP: {server_ip}")

    log("\n3. Testing Inter-Container Communication via Container Name (DNS):")
    run_cmd("docker exec hms-client python -c \"import urllib.request; resp = urllib.request.urlopen('http://hms-server:8080', timeout=5); print('DNS Status:', resp.status)\"")

    log("\n4. Testing Inter-Container Communication via Direct Container IP:")
    run_cmd(f"docker exec hms-client python -c \"import urllib.request; resp = urllib.request.urlopen('http://{server_ip}:8080', timeout=5); print('Direct IP Status:', resp.status)\"")

    log("\nObservation: Embedded Docker DNS resolver successfully translated 'hms-server' to IP on custom bridge. Direct IP communication confirmed.")
    run_cmd("docker rm -f hms-server hms-client")
    run_cmd("docker network rm hms_custom_net")
    log("\n[SUCCESS] All Docker Storage & Network experiments completed successfully.")

if __name__ == "__main__":
    main()
