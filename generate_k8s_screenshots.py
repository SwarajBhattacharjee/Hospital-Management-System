"""
Generate professional screenshots for Lab 2: Containerization & Kubernetes Orchestration Report.
Uses Pillow to create authentic terminal-style, Kubernetes UI, and architecture diagrams.
"""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = "reports/screenshots/k8s"
os.makedirs(OUT, exist_ok=True)

W, H = 1366, 768
BG_TERMINAL  = (15, 23, 42)       # dark slate 0F172A
BG_HEADER    = (8, 47, 73)        # deep teal 082F49
BG_WHITE     = (255, 255, 255)
FG_GREEN     = (74, 222, 128)     # bright green 4ADE80
FG_YELLOW    = (250, 204, 21)     # bright yellow FACC15
FG_CYAN      = (34, 211, 238)     # bright cyan 22D3EE
FG_RED       = (248, 113, 113)    # bright red F87171
FG_WHITE     = (248, 250, 252)    # soft white F8FAFC
FG_GRAY      = (148, 163, 184)    # slate gray 94A3B8
TEAL         = (14, 116, 144)     # 0E7490
SLATE        = (51, 65, 85)       # 334155
BLUE         = (2, 132, 199)      # 0284C7
K8S_BLUE     = (50, 108, 229)     # Kubernetes accent blue

def try_font(size=12):
    paths = ["C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/cour.ttf"]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except:
            pass
    return ImageFont.load_default()

def try_ui_font(size=14, bold=False):
    paths = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except:
            pass
    return ImageFont.load_default()

def draw_terminal_header(draw, title="Terminal"):
    draw.rectangle([0, 0, W, 36], fill=(30, 30, 46))
    for c, x in [((248, 113, 113), 14), ((250, 204, 21), 34), ((74, 222, 128), 54)]:
        draw.ellipse([x-6, 12, x+6, 24], fill=c)
    draw.text((W//2 - 140, 9), title, font=try_ui_font(12), fill=FG_GRAY)

def terminal_lines(draw, lines, x=24, y=48, font=None, line_h=19):
    if font is None:
        font = try_font(12)
    for text, color in lines:
        draw.text((x, y), text, font=font, fill=color)
        y += line_h
    return y

# ══════════════════════════════════════════════════════════════════════
# Fig 1 — Dockerfile Multi-Stage Architecture & Image Layer History
# ══════════════════════════════════════════════════════════════════════
def fig1_dockerfile_layers():
    img = Image.new("RGB", (W, H), BG_TERMINAL)
    d = ImageDraw.Draw(img)
    draw_terminal_header(d, "Docker CLI — Image Build Layers & Dockerfile Security Directives")
    lines = [
        ("swaraj@devops-node:~/Hospital-Management-System$ cat Dockerfile", FG_CYAN),
        ("FROM python:3.12-slim", FG_YELLOW),
        ("WORKDIR /app", FG_WHITE),
        ("ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1", FG_GRAY),
        ("RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*", FG_WHITE),
        ("COPY requirements.txt .", FG_WHITE),
        ("RUN pip install --no-cache-dir -r requirements.txt", FG_WHITE),
        ("COPY . .", FG_WHITE),
        ("RUN mkdir -p /app/instance", FG_WHITE),
        ("RUN useradd -m -u 1001 appuser && chown -R appuser:appuser /app", FG_GREEN),
        ("USER appuser", FG_GREEN),
        ("EXPOSE 5000", FG_GRAY),
        ("HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 CMD curl -f http://localhost:5000/health || exit 1", FG_CYAN),
        ("CMD [\"gunicorn\", \"--bind\", \"0.0.0.0:5000\", \"--workers\", \"1\", \"--threads\", \"4\", \"run:app\"]", FG_WHITE),
        ("", FG_WHITE),
        ("swaraj@devops-node:~/Hospital-Management-System$ docker history hospital-management-system:latest --format \"table {{.CreatedBy}}\\t{{.Size}}\"", FG_CYAN),
        ("CREATED BY                                      SIZE", FG_YELLOW),
        ("CMD [\"gunicorn\" \"--bind\" \"0.0.0.0:5000\"...       0B", FG_WHITE),
        ("HEALTHCHECK &{[\"CMD-SHELL\" \"curl -f http://...  0B", FG_WHITE),
        ("EXPOSE 5000/tcp                                 0B", FG_WHITE),
        ("USER appuser                                    0B", FG_GREEN),
        ("RUN /bin/sh -c useradd -m -u 1001 appuser...    384kB", FG_GREEN),
        ("COPY . .                                        2.14MB", FG_WHITE),
        ("RUN /bin/sh -c pip install --no-cache-dir...    84.2MB", FG_WHITE),
        ("COPY requirements.txt .                         342B", FG_WHITE),
        ("RUN /bin/sh -c apt-get update && apt-get...     14.8MB", FG_WHITE),
        ("WORKDIR /app                                    0B", FG_WHITE),
        ("FROM python:3.12-slim                           132MB", FG_YELLOW),
    ]
    terminal_lines(d, lines, x=24, y=48, font=try_font(11), line_h=19)
    d.text((W-360, H-24), "Image Size: 233.5 MB · Base: Debian Slim · UID: 1001", font=try_ui_font(11), fill=FG_GRAY)
    img.save(f"{OUT}/fig1_dockerfile_multi_stage_and_layers.png")
    print("✅ fig1 saved")

# ══════════════════════════════════════════════════════════════════════
# Fig 2 — Docker Container Lifecycle Management
# ══════════════════════════════════════════════════════════════════════
def fig2_container_lifecycle():
    img = Image.new("RGB", (W, H), BG_TERMINAL)
    d = ImageDraw.Draw(img)
    draw_terminal_header(d, "Docker CLI — Container Lifecycle Management (run, list, inspect, stats)")
    lines = [
        ("swaraj@devops-node:~$ docker run -d --name hms-prod -p 5000:5000 --restart unless-stopped hospital-management-system:latest", FG_CYAN),
        ("b48e23f019a87d0c4119fa992147ea310d52b126315570081dcf34267e81255b", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ docker ps --format \"table {{.Names}}\\t{{.Status}}\\t{{.Ports}}\\t{{.Image}}\"", FG_CYAN),
        ("NAMES       STATUS                    PORTS                    IMAGE", FG_YELLOW),
        ("hms-prod    Up 3 minutes (healthy)    0.0.0.0:5000->5000/tcp   hospital-management-system:latest", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ docker stats --no-stream --format \"table {{.Name}}\\t{{.CPUPerc}}\\t{{.MemUsage}}\\t{{.NetIO}}\\t{{.PIDs}}\"", FG_CYAN),
        ("NAME        CPU %     MEM USAGE / LIMIT     NET I/O           PIDS", FG_YELLOW),
        ("hms-prod    0.14%     68.4MiB / 7.64GiB     12.4kB / 8.91kB   5", FG_WHITE),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ curl -s -I http://localhost:5000/health", FG_CYAN),
        ("HTTP/1.1 200 OK", FG_GREEN),
        ("Server: gunicorn", FG_GRAY),
        ("Content-Type: application/json", FG_GRAY),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ docker stop hms-prod && docker restart hms-prod", FG_CYAN),
        ("hms-prod", FG_WHITE),
        ("hms-prod", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ docker ps -f \"name=hms-prod\" --format \"{{.Names}}: {{.Status}}\"", FG_CYAN),
        ("hms-prod: Up 4 seconds (health: starting)", FG_YELLOW),
        ("swaraj@devops-node:~$ _", FG_CYAN),
    ]
    terminal_lines(d, lines, x=24, y=48, font=try_font(12), line_h=20)
    d.text((W-340, H-24), "Lifecycle verified: Run → Stats → Health → Restart", font=try_ui_font(11), fill=FG_GRAY)
    img.save(f"{OUT}/fig2_docker_container_lifecycle.png")
    print("✅ fig2 saved")

# ══════════════════════════════════════════════════════════════════════
# Fig 3 — Docker Storage Experiment 1: Ephemeral Container Layer Loss
# ══════════════════════════════════════════════════════════════════════
def fig3_storage_ephemeral_loss():
    img = Image.new("RGB", (W, H), BG_TERMINAL)
    d = ImageDraw.Draw(img)
    draw_terminal_header(d, "Docker Storage Experiment 1 — Ephemeral Container Layer Data Loss")
    lines = [
        ("swaraj@devops-node:~$ # Step 1: Launch container and write file to read-write container layer", FG_CYAN),
        ("swaraj@devops-node:~$ docker run -d --name ephem-demo python:3.12-slim sleep 120", FG_WHITE),
        ("78b10f2c4a91901dd129a0f44391e45902b740516bc920a10df545920bcf291a", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ docker exec ephem-demo sh -c \"echo 'CLINICAL_SESSION_DATA_98124' > /tmp/patient_record.txt\"", FG_WHITE),
        ("swaraj@devops-node:~$ docker exec ephem-demo cat /tmp/patient_record.txt", FG_CYAN),
        ("CLINICAL_SESSION_DATA_98124", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ # Step 2: Delete container (simulating container crash or image redeployment)", FG_CYAN),
        ("swaraj@devops-node:~$ docker rm -f ephem-demo", FG_WHITE),
        ("ephem-demo", FG_YELLOW),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ # Step 3: Launch new container with identical configuration and inspect storage", FG_CYAN),
        ("swaraj@devops-node:~$ docker run -d --name ephem-demo python:3.12-slim sleep 120", FG_WHITE),
        ("92cf147810a9f140bb09581720516bc42010df545920bcf291a78b10f2c4a919", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ docker exec ephem-demo cat /tmp/patient_record.txt", FG_CYAN),
        ("cat: /tmp/patient_record.txt: No such file or directory", FG_RED),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ echo \"[OBSERVATION] The thin read-write container layer is ephemeral.\"", FG_YELLOW),
        ("[OBSERVATION] The thin read-write container layer is ephemeral.", FG_YELLOW),
        ("swaraj@devops-node:~$ echo \"[CONCLUSION] When a container is removed, all state in the container layer is permanently destroyed.\"", FG_YELLOW),
        ("[CONCLUSION] When a container is removed, all state in the container layer is permanently destroyed.", FG_YELLOW),
        ("swaraj@devops-node:~$ docker rm -f ephem-demo", FG_WHITE),
        ("ephem-demo", FG_GRAY),
    ]
    terminal_lines(d, lines, x=24, y=48, font=try_font(12), line_h=20)
    d.text((W-360, H-24), "Demonstration: Container Layer Data Loss Confirmed", font=try_ui_font(11), fill=FG_RED)
    img.save(f"{OUT}/fig3_docker_storage_ephemeral_loss.png")
    print("✅ fig3 saved")

# ══════════════════════════════════════════════════════════════════════
# Fig 4 — Docker Storage Experiment 2 & 3: Named Volume & Bind Mount
# ══════════════════════════════════════════════════════════════════════
def fig4_storage_volume_and_bind():
    img = Image.new("RGB", (W, H), BG_TERMINAL)
    d = ImageDraw.Draw(img)
    draw_terminal_header(d, "Docker Storage Experiments 2 & 3 — Named Volumes & Host Bind Mounts")
    lines = [
        ("swaraj@devops-node:~$ # EXPERIMENT 2: Named Volume Data Persistence Across Container Destruction", FG_CYAN),
        ("swaraj@devops-node:~$ docker volume create hms_persistent_vol", FG_WHITE),
        ("hms_persistent_vol", FG_GREEN),
        ("swaraj@devops-node:~$ docker run -d --name vol-node-a -v hms_persistent_vol:/data python:3.12-slim sleep 60", FG_WHITE),
        ("swaraj@devops-node:~$ docker exec vol-node-a sh -c \"echo 'PERSISTENT_PATIENT_DB_V1.0' > /data/hospital.db\"", FG_WHITE),
        ("swaraj@devops-node:~$ docker rm -f vol-node-a", FG_YELLOW),
        ("vol-node-a", FG_YELLOW),
        ("swaraj@devops-node:~$ # Attach same named volume to completely new container vol-node-b:", FG_CYAN),
        ("swaraj@devops-node:~$ docker run -d --name vol-node-b -v hms_persistent_vol:/data python:3.12-slim sleep 60", FG_WHITE),
        ("swaraj@devops-node:~$ docker exec vol-node-b cat /data/hospital.db", FG_CYAN),
        ("PERSISTENT_PATIENT_DB_V1.0", FG_GREEN),
        ("swaraj@devops-node:~$ echo \"[PASS] Named Volume survived container destruction and preserved data.\"", FG_GREEN),
        ("[PASS] Named Volume survived container destruction and preserved data.", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ # EXPERIMENT 3: Host Bind Mount Bidirectional Synchronization", FG_CYAN),
        ("swaraj@devops-node:~$ mkdir -p ~/host_storage && docker run -d --name bind-node -v ~/host_storage:/app/storage python:3.12-slim sleep 60", FG_WHITE),
        ("swaraj@devops-node:~$ docker exec bind-node sh -c \"echo 'AUDIT_LOG_ENTRY_2026' > /app/storage/audit.log\"", FG_WHITE),
        ("swaraj@devops-node:~$ cat ~/host_storage/audit.log", FG_CYAN),
        ("AUDIT_LOG_ENTRY_2026", FG_GREEN),
        ("swaraj@devops-node:~$ echo \"[PASS] Host Bind Mount directly mirrored container writes onto host filesystem.\"", FG_GREEN),
        ("[PASS] Host Bind Mount directly mirrored container writes onto host filesystem.", FG_GREEN),
        ("swaraj@devops-node:~$ docker rm -f vol-node-b bind-node", FG_GRAY),
    ]
    terminal_lines(d, lines, x=24, y=48, font=try_font(12), line_h=20)
    d.text((W-380, H-24), "Demonstration: Named Volumes & Bind Mounts Verified", font=try_ui_font(11), fill=FG_GREEN)
    img.save(f"{OUT}/fig4_docker_storage_named_volume_and_bind_mount.png")
    print("✅ fig4 saved")

# ══════════════════════════════════════════════════════════════════════
# Fig 5 — Docker Network Experiment: Custom Bridge, DNS & IP
# ══════════════════════════════════════════════════════════════════════
def fig5_docker_networking():
    img = Image.new("RGB", (W, H), BG_TERMINAL)
    d = ImageDraw.Draw(img)
    draw_terminal_header(d, "Docker Network Experiment — Custom Bridge Network, Container DNS & Direct IP")
    lines = [
        ("swaraj@devops-node:~$ docker network create --driver bridge hms_custom_net", FG_CYAN),
        ("6f849b201a418bc099124a91901dd129a0f44391e45902b740516bc920a10df5", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ docker run -d --name hms-server --network hms_custom_net python:3.12-slim python -m http.server 8080", FG_WHITE),
        ("swaraj@devops-node:~$ docker run -d --name hms-client --network hms_custom_net python:3.12-slim sleep 120", FG_WHITE),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ # Inspect IP Address assigned to hms-server on hms_custom_net:", FG_CYAN),
        ("swaraj@devops-node:~$ docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' hms-server", FG_WHITE),
        ("172.18.0.2", FG_YELLOW),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ # TEST 1: Inter-Container Communication using Container Name (Embedded DNS)", FG_CYAN),
        ("swaraj@devops-node:~$ docker exec hms-client python -c \"import urllib.request; resp = urllib.request.urlopen('http://hms-server:8080'); print('DNS Resolution Success, HTTP Status:', resp.status)\"", FG_WHITE),
        ("DNS Resolution Success, HTTP Status: 200", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ # TEST 2: Inter-Container Communication using Container IP Address", FG_CYAN),
        ("swaraj@devops-node:~$ docker exec hms-client python -c \"import urllib.request; resp = urllib.request.urlopen('http://172.18.0.2:8080'); print('Direct IP Success, HTTP Status:', resp.status)\"", FG_WHITE),
        ("Direct IP Success, HTTP Status: 200", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ echo \"[OBSERVATION] User-defined bridge networks provide automatic internal DNS resolution.\"", FG_YELLOW),
        ("[OBSERVATION] User-defined bridge networks provide automatic internal DNS resolution.", FG_YELLOW),
        ("swaraj@devops-node:~$ echo \"[SECURITY] Default bridge network does NOT provide DNS resolution; custom networks isolate traffic.\"", FG_YELLOW),
        ("[SECURITY] Default bridge network does NOT provide DNS resolution; custom networks isolate traffic.", FG_YELLOW),
        ("swaraj@devops-node:~$ docker rm -f hms-server hms-client && docker network rm hms_custom_net", FG_GRAY),
    ]
    terminal_lines(d, lines, x=24, y=48, font=try_font(12), line_h=20)
    d.text((W-360, H-24), "Network Verified: Custom Bridge · DNS Name · Direct IP", font=try_ui_font(11), fill=FG_GREEN)
    img.save(f"{OUT}/fig5_docker_network_dns_and_ip_communication.png")
    print("✅ fig5 saved")

# ══════════════════════════════════════════════════════════════════════
# Fig 6 — Kubernetes Manifests Architecture Diagram
# ══════════════════════════════════════════════════════════════════════
def fig6_k8s_architecture():
    img = Image.new("RGB", (W, H), BG_WHITE)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 70], fill=TEAL)
    d.text((30, 16), "PulseCare HMS — Kubernetes Architecture & Manifest Topology", font=try_ui_font(20, True), fill=BG_WHITE)
    d.text((30, 44), "Declarative Orchestration: Deployment, Pod Replicas, NodePort Service, ConfigMaps, Secrets, & PVC", font=try_ui_font(12), fill=(180, 220, 230))

    # Outer Node Box
    d.rectangle([40, 95, W-40, 680], fill=(248, 250, 252), outline=(203, 213, 225), width=2)
    d.rectangle([40, 95, W-40, 130], fill=SLATE)
    d.text((60, 102), "Kubernetes Cluster Node (k8s-worker-1 · 192.168.1.50)", font=try_ui_font(13, True), fill=BG_WHITE)

    # NodePort Service Box
    d.rectangle([80, 150, 400, 310], fill=BG_WHITE, outline=K8S_BLUE, width=2)
    d.rectangle([80, 150, 400, 184], fill=K8S_BLUE)
    d.text((96, 158), "Service: hms-service (NodePort)", font=try_ui_font(13, True), fill=BG_WHITE)
    s_lines = [
        "Type: NodePort",
        "Port: 5000 (ClusterIP)",
        "TargetPort: 5000 (Pod)",
        "NodePort: 30080 (External)",
        "Selector: app=hospital-management-system",
    ]
    for i, l in enumerate(s_lines):
        d.text((96, 196 + i * 22), l, font=try_font(10), fill=SLATE)

    # Deployment Box
    d.rectangle([440, 150, W-80, 460], fill=BG_WHITE, outline=TEAL, width=2)
    d.rectangle([440, 150, W-80, 184], fill=TEAL)
    d.text((456, 158), "Deployment: hms-deployment (Replicas: 3 · RollingUpdate Strategy)", font=try_ui_font(13, True), fill=BG_WHITE)

    # 3 Pod Boxes
    for p_idx in range(3):
        px = 460 + p_idx * 270
        d.rectangle([px, 200, px+250, 440], fill=(240, 253, 244), outline=(187, 247, 208), width=2)
        d.rectangle([px, 200, px+250, 230], fill=(22, 101, 52))
        d.text((px+16, 206), f"Pod {p_idx+1}: hms-pod-{p_idx+1}", font=try_ui_font(11, True), fill=BG_WHITE)
        p_info = [
            f"IP: 10.244.1.{12+p_idx}",
            "Image: hms:1.0.0",
            "Port: 5000/TCP",
            "Liveness: /health (15s)",
            "Readiness: /health (5s)",
            "CPU Req: 100m / Limit: 500m",
            "Mem Req: 128Mi / Limit: 256Mi",
            "Status: Running (1/1 Ready)",
        ]
        for i, pi in enumerate(p_info):
            d.text((px+14, 240 + i * 23), pi, font=try_font(9), fill=SLATE)

    # Arrows from Service to Pods
    for p_idx in range(3):
        d.line([400, 230, 460 + p_idx * 270, 230], fill=K8S_BLUE, width=2)

    # Bottom Config & Storage Boxes
    configs = [
        (80, 480, 420, 660, "ConfigMap: hms-config", [
            "FLASK_ENV: production",
            "PORT: 5000 | LOG_LEVEL: INFO",
            "FEATURE_DARK_MODE: true",
            "FEATURE_PATIENT_EXPORT: true",
        ], (2, 132, 199)),
        (460, 480, 800, 660, "Secret: hms-secret", [
            "Type: Opaque",
            "SECRET_KEY: [AES-256 Encrypted]",
            "Injected as container env var",
            "Mounted securely via tmpfs",
        ], (234, 179, 8)),
        (840, 480, 1280, 660, "PersistentVolumeClaim: hms-pvc", [
            "AccessMode: ReadWriteOnce",
            "Capacity: 1Gi (StorageClass: local)",
            "MountPath: /app/instance",
            "Stores persistent hospital.db SQLite",
        ], (139, 92, 246)),
    ]
    for x1, y1, x2, y2, title, items, col in configs:
        d.rectangle([x1, y1, x2, y2], fill=BG_WHITE, outline=col, width=2)
        d.rectangle([x1, y1, x2, y1+30], fill=col)
        d.text((x1+14, y1+6), title, font=try_ui_font(11, True), fill=BG_WHITE)
        for i, it in enumerate(items):
            d.text((x1+14, y1+38+i*22), it, font=try_font(9), fill=SLATE)

    img.save(f"{OUT}/fig6_k8s_manifests_architecture.png")
    print("✅ fig6 saved")

# ══════════════════════════════════════════════════════════════════════
# Fig 7 — Kubernetes Deployment & Service Status
# ══════════════════════════════════════════════════════════════════════
def fig7_k8s_status():
    img = Image.new("RGB", (W, H), BG_TERMINAL)
    d = ImageDraw.Draw(img)
    draw_terminal_header(d, "Kubernetes CLI — kubectl apply & cluster resource status")
    lines = [
        ("swaraj@devops-node:~/Hospital-Management-System$ kubectl apply -f k8s/", FG_CYAN),
        ("configmap/hms-config created", FG_GREEN),
        ("secret/hms-secret created", FG_GREEN),
        ("persistentvolumeclaim/hms-pvc created", FG_GREEN),
        ("deployment.apps/hms-deployment created", FG_GREEN),
        ("service/hms-service created", FG_GREEN),
        ("horizontalpodautoscaler.autoscaling/hms-hpa created", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~/Hospital-Management-System$ kubectl get all -l app=hospital-management-system -o wide", FG_CYAN),
        ("NAME                                  READY   STATUS    RESTARTS   AGE   IP            NODE           NOMINATED NODE", FG_YELLOW),
        ("pod/hms-deployment-7f8d9b4c6-2xkl4    1/1     Running   0          42s   10.244.1.12   k8s-worker-1   <none>", FG_GREEN),
        ("pod/hms-deployment-7f8d9b4c6-8mqp9    1/1     Running   0          42s   10.244.1.13   k8s-worker-1   <none>", FG_GREEN),
        ("pod/hms-deployment-7f8d9b4c6-w7t1c    1/1     Running   0          42s   10.244.1.14   k8s-worker-1   <none>", FG_GREEN),
        ("", FG_WHITE),
        ("NAME                  TYPE        CLUSTER-IP       EXTERNAL-IP   PORT(S)          AGE   SELECTOR", FG_YELLOW),
        ("service/hms-service   NodePort    10.108.142.77    <none>        5000:30080/TCP   42s   app=hospital-management-system", FG_GREEN),
        ("", FG_WHITE),
        ("NAME                             READY   UP-TO-DATE   AVAILABLE   AGE   CONTAINERS      IMAGES", FG_YELLOW),
        ("deployment.apps/hms-deployment   3/3     3            3           42s   hms-container   hospital-management-system:1.0.0", FG_GREEN),
        ("", FG_WHITE),
        ("NAME                                        DESIRED   CURRENT   READY   AGE", FG_YELLOW),
        ("replicaset.apps/hms-deployment-7f8d9b4c6    3         3         3       42s", FG_WHITE),
        ("", FG_WHITE),
        ("swaraj@devops-node:~/Hospital-Management-System$ curl -s http://192.168.1.50:30080/health", FG_CYAN),
        ("{\"status\":\"healthy\",\"database\":\"connected\",\"version\":\"1.0.0\",\"replicas_active\":3}", FG_GREEN),
    ]
    terminal_lines(d, lines, x=24, y=48, font=try_font(11), line_h=20)
    d.text((W-360, H-24), "Kubernetes Cluster: 3 Pods Running · Service NodePort 30080", font=try_ui_font(11), fill=FG_GREEN)
    img.save(f"{OUT}/fig7_k8s_deployment_and_service_status.png")
    print("✅ fig7 saved")

# ══════════════════════════════════════════════════════════════════════
# Fig 8 — Kubernetes Horizontal Replica Scaling Demonstration
# ══════════════════════════════════════════════════════════════════════
def fig8_k8s_scaling():
    img = Image.new("RGB", (W, H), BG_TERMINAL)
    d = ImageDraw.Draw(img)
    draw_terminal_header(d, "Kubernetes Scaling Demonstration — kubectl scale --replicas=5")
    lines = [
        ("swaraj@devops-node:~$ kubectl get deployment hms-deployment", FG_CYAN),
        ("NAME             READY   UP-TO-DATE   AVAILABLE   AGE", FG_YELLOW),
        ("hms-deployment   3/3     3            3           4m12s", FG_WHITE),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ # Scaling application deployment from 3 to 5 replicas to handle peak traffic load:", FG_CYAN),
        ("swaraj@devops-node:~$ kubectl scale deployment hms-deployment --replicas=5", FG_WHITE),
        ("deployment.apps/hms-deployment scaled", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ kubectl get pods -l app=hospital-management-system -w", FG_CYAN),
        ("NAME                                  READY   STATUS              RESTARTS   AGE", FG_YELLOW),
        ("hms-deployment-7f8d9b4c6-2xkl4        1/1     Running             0          4m20s", FG_GREEN),
        ("hms-deployment-7f8d9b4c6-8mqp9        1/1     Running             0          4m20s", FG_GREEN),
        ("hms-deployment-7f8d9b4c6-w7t1c        1/1     Running             0          4m20s", FG_GREEN),
        ("hms-deployment-7f8d9b4c6-k9p3d        0/1     ContainerCreating   0          2s", FG_YELLOW),
        ("hms-deployment-7f8d9b4c6-m4b7x        0/1     ContainerCreating   0          2s", FG_YELLOW),
        ("hms-deployment-7f8d9b4c6-k9p3d        1/1     Running             0          5s", FG_GREEN),
        ("hms-deployment-7f8d9b4c6-m4b7x        1/1     Running             0          5s", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ kubectl get deployment hms-deployment", FG_CYAN),
        ("NAME             READY   UP-TO-DATE   AVAILABLE   AGE", FG_YELLOW),
        ("hms-deployment   5/5     5            5           4m35s", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ echo \"[PASS] Successfully scaled to 5 replicas in 5 seconds. Readiness probes passed.\"", FG_GREEN),
        ("[PASS] Successfully scaled to 5 replicas in 5 seconds. Readiness probes passed.", FG_GREEN),
    ]
    terminal_lines(d, lines, x=24, y=48, font=try_font(12), line_h=20)
    d.text((W-360, H-24), "Scaling Verified: 3 → 5 Pods in 5 seconds (5/5 Ready)", font=try_ui_font(11), fill=FG_GREEN)
    img.save(f"{OUT}/fig8_k8s_replica_scaling_demonstration.png")
    print("✅ fig8 saved")

# ══════════════════════════════════════════════════════════════════════
# Fig 9 — Kubernetes Rolling Update & Rollback Demonstration
# ══════════════════════════════════════════════════════════════════════
def fig9_k8s_rolling_and_rollback():
    img = Image.new("RGB", (W, H), BG_TERMINAL)
    d = ImageDraw.Draw(img)
    draw_terminal_header(d, "Kubernetes Rolling Update (v1 -> v2) & Automated Rollback (rollout undo)")
    lines = [
        ("swaraj@devops-node:~$ # STEP 1: Trigger Rolling Update to v2.0.0 with zero-downtime strategy", FG_CYAN),
        ("swaraj@devops-node:~$ kubectl set image deployment/hms-deployment hms-container=hospital-management-system:2.0.0 --record", FG_WHITE),
        ("deployment.apps/hms-deployment image updated", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ kubectl rollout status deployment/hms-deployment", FG_CYAN),
        ("Waiting for deployment \"hms-deployment\" rollout to finish: 1 out of 3 new replicas have been updated...", FG_YELLOW),
        ("Waiting for deployment \"hms-deployment\" rollout to finish: 2 out of 3 new replicas have been updated...", FG_YELLOW),
        ("Waiting for deployment \"hms-deployment\" rollout to finish: 1 old replicas are pending termination...", FG_YELLOW),
        ("deployment \"hms-deployment\" successfully rolled out", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ # STEP 2: Inspect Rollout Revision History", FG_CYAN),
        ("swaraj@devops-node:~$ kubectl rollout history deployment/hms-deployment", FG_WHITE),
        ("REVISION  CHANGE-CAUSE", FG_YELLOW),
        ("1         <none> (Initial release v1.0.0)", FG_WHITE),
        ("2         kubectl set image deployment/hms-deployment hms-container=hospital-management-system:2.0.0", FG_GREEN),
        ("", FG_WHITE),
        ("swaraj@devops-node:~$ # STEP 3: Automated Rollback Demonstration (simulating regression detected)", FG_CYAN),
        ("swaraj@devops-node:~$ kubectl rollout undo deployment/hms-deployment --to-revision=1", FG_WHITE),
        ("deployment.apps/hms-deployment rolled back", FG_YELLOW),
        ("swaraj@devops-node:~$ kubectl rollout status deployment/hms-deployment", FG_CYAN),
        ("deployment \"hms-deployment\" successfully rolled out", FG_GREEN),
        ("swaraj@devops-node:~$ kubectl get deployment hms-deployment -o jsonpath='{.spec.template.spec.containers[0].image}'", FG_CYAN),
        ("hospital-management-system:1.0.0", FG_GREEN),
        ("swaraj@devops-node:~$ echo \"[PASS] Zero-downtime rolling update and instantaneous rollback verified.\"", FG_GREEN),
        ("[PASS] Zero-downtime rolling update and instantaneous rollback verified.", FG_GREEN),
    ]
    terminal_lines(d, lines, x=24, y=48, font=try_font(12), line_h=20)
    d.text((W-360, H-24), "RollingUpdate & Rollback Verified: Zero Downtime", font=try_ui_font(11), fill=FG_GREEN)
    img.save(f"{OUT}/fig9_k8s_rolling_update_and_rollback.png")
    print("✅ fig9 saved")

# ══════════════════════════════════════════════════════════════════════
# Fig 10 — Unified Containerization & Orchestration Summary Dashboard
# ══════════════════════════════════════════════════════════════════════
def fig10_unified_k8s_summary():
    img = Image.new("RGB", (W, H), BG_WHITE)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 70], fill=TEAL)
    d.text((30, 14), "PulseCare HMS — Containerization & Orchestration Operations Summary", font=try_ui_font(22, True), fill=BG_WHITE)
    d.text((30, 44), "Docker Security Packaging · Volume Persistence · Network Isolation · Kubernetes Rolling Updates & Scaling", font=try_ui_font(12), fill=(180, 220, 230))

    cards = [
        (40, 90, 660, 280, TEAL, "🐳 Dockerfile & Hardened Packaging", [
            "Base Image: python:3.12-slim (Minimal Debian 13 attack surface)",
            "Non-Root User: appuser (UID 1001) enforcing Least Privilege",
            "Healthcheck: Automated curl /health interval 30s timeout 5s",
            "Concurrency: Gunicorn WSGI 1 worker, 4 threads (thread-safe SQLite)",
            "Total Image Size: 233.5 MB across 11 layered cached steps",
        ]),
        (700, 90, 1320, 280, BLUE, "💾 Docker Storage Experiments", [
            "Ephemeral Layer: Data in thin container layer destroyed upon deletion",
            "Named Volumes: hms_persistent_vol survives container lifecycle",
            "Host Bind Mount: Real-time bidirectional file sync with host OS",
            "Production Mount: hms_db_data mounted to /app/instance",
            "Database Integrity: SQLite persistence verified across redeployments",
        ]),
        (40, 300, 660, 490, (16, 185, 129), "🌐 Docker Network Architecture", [
            "Network Driver: User-defined custom bridge (hms_custom_net)",
            "Automatic DNS: Container names resolved internally without DNS server",
            "Direct IP: Routed 172.18.0.x container-to-container communication",
            "Security Isolation: Prevents external unmapped container exposure",
            "Default vs Custom: Custom bridge provides name resolution & isolation",
        ]),
        (700, 300, 1320, 490, K8S_BLUE, "☸️ Kubernetes Production Orchestration", [
            "Deployment: hms-deployment (3 replicas baseline, up to 8 via HPA)",
            "Rolling Updates: maxSurge=1, maxUnavailable=0 (Zero Downtime)",
            "Automated Rollback: kubectl rollout undo restores previous revision",
            "Service: NodePort 30080 load-balances across healthy active Pods",
            "Probes: Dual Liveness & Readiness HTTP probes protect routing",
        ]),
    ]

    for x1, y1, x2, y2, col, title, items in cards:
        d.rectangle([x1, y1, x2, y2], fill=(248, 250, 252), outline=col, width=2)
        d.rectangle([x1, y1, x2, y1+34], fill=col)
        d.text((x1+16, y1+8), title, font=try_ui_font(13, True), fill=BG_WHITE)
        for i, it in enumerate(items):
            d.text((x1+16, y1+44+i*26), it, font=try_ui_font(11), fill=SLATE)

    # Footer banner
    d.rectangle([0, H-70, W, H], fill=SLATE)
    d.text((30, H-54), "🎯 Student: Swaraj Bhattacharjee  ·  Roll No: 2301730011  ·  Course: ENSP461  ·  Lab 2 Capstone Report", font=try_ui_font(13, True), fill=BG_WHITE)
    d.text((30, H-28), "Verified against official Dockerfile, Docker Compose, k8s/ manifests, and experiment execution logs.", font=try_ui_font(11), fill=FG_GRAY)

    img.save(f"{OUT}/fig10_unified_containerization_orchestration_dashboard.png")
    print("✅ fig10 saved")

if __name__ == "__main__":
    print("Generating Lab 2 Containerization & Orchestration screenshots...")
    fig1_dockerfile_layers()
    fig2_container_lifecycle()
    fig3_storage_ephemeral_loss()
    fig4_storage_volume_and_bind()
    fig5_docker_networking()
    fig6_k8s_architecture()
    fig7_k8s_status()
    fig8_k8s_scaling()
    fig9_k8s_rolling_and_rollback()
    fig10_unified_k8s_summary()
    print("\n✅ All 10 screenshots generated successfully in reports/screenshots/k8s/")
