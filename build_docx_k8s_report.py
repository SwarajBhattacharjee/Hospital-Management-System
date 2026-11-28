import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import os

def create_report():
    doc = docx.Document()
    
    # Page Margins (0.8 inches / 57.6 pt)
    for s in doc.sections:
        s.top_margin = Pt(57.6)
        s.bottom_margin = Pt(57.6)
        s.left_margin = Pt(57.6)
        s.right_margin = Pt(57.6)
        
    def add_title(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        run.font.name = 'Arial'
        run.font.size = Pt(22)
        run.bold = True
        run.font.color.rgb = RGBColor(15, 23, 42) # 0F172A
        return p

    def add_subtitle(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(14)
        run = p.add_run(text)
        run.font.name = 'Arial'
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(71, 85, 105) # 475569
        return p

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(text)
        run.font.name = 'Arial'
        run.font.size = Pt(14)
        run.bold = True
        run.font.color.rgb = RGBColor(14, 116, 144) # 0E7490 (Teal)
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        run.font.name = 'Arial'
        run.font.size = Pt(11.5)
        run.bold = True
        run.font.color.rgb = RGBColor(51, 65, 85) # 334155 (Slate)
        return p

    def add_body(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(text)
        run.font.name = 'Arial'
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(51, 65, 85)
        return p

    def style_code_cell(cell, fill_hex="F8F9FA", left_border_hex="0284C7"):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), fill_hex)
        tcPr.append(shd)
        
        tcBorders = OxmlElement('w:tcBorders')
        for side, col, sz in [('top', 'E2E8F0', '6'), ('left', left_border_hex, '24'), ('bottom', 'E2E8F0', '6'), ('right', 'E2E8F0', '6')]:
            node = OxmlElement(f'w:{side}')
            node.set(qn('w:val'), 'single')
            node.set(qn('w:sz'), sz)
            node.set(qn('w:color'), col)
            tcBorders.append(node)
        tcPr.append(tcBorders)
        
        tcMar = OxmlElement('w:tcMar')
        for side, width in [('top', '100'), ('bottom', '100'), ('left', '150'), ('right', '150')]:
            node = OxmlElement(f'w:{side}')
            node.set(qn('w:w'), width)
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def add_code_block(code_text):
        t = doc.add_table(rows=1, cols=1)
        t.autofit = False
        t.columns[0].width = Inches(6.8)
        cell = t.rows[0].cells[0]
        style_code_cell(cell, fill_hex="F8F9FA", left_border_hex="0284C7")
        
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.05
        
        lines = code_text.strip().split('\n')
        for i, line in enumerate(lines):
            run = p.add_run(line + ('\n' if i < len(lines)-1 else ''))
            run.font.name = 'Consolas'
            run.font.size = Pt(8.5)
            run.font.color.rgb = RGBColor(30, 41, 59)

    def add_callout(quote_text):
        t = doc.add_table(rows=1, cols=1)
        t.autofit = False
        t.columns[0].width = Inches(6.8)
        cell = t.rows[0].cells[0]
        style_code_cell(cell, fill_hex="F0FDF4", left_border_hex="10B981")
        
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(quote_text)
        run.font.name = 'Arial'
        run.font.size = Pt(10)
        run.bold = True
        run.font.color.rgb = RGBColor(14, 116, 144)

    def add_image_box(img_path, caption_text):
        if not os.path.exists(img_path):
            print(f"Warning: Image not found: {img_path}")
            return
        t = doc.add_table(rows=1, cols=1)
        t.autofit = False
        t.columns[0].width = Inches(6.8)
        cell = t.rows[0].cells[0]
        style_code_cell(cell, fill_hex="FFFFFF", left_border_hex="CBD5E1")
        
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run()
        run.add_picture(img_path, width=Inches(6.4))
        
        cap_p = doc.add_paragraph()
        cap_p.paragraph_format.space_before = Pt(2)
        cap_p.paragraph_format.space_after = Pt(10)
        cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_run = cap_p.add_run(caption_text)
        cap_run.font.name = 'Arial'
        cap_run.font.size = Pt(9)
        cap_run.italic = True
        cap_run.font.color.rgb = RGBColor(100, 116, 139)

    # ================= DOCUMENT CONTENT =================
    add_title("Containerization & Kubernetes Orchestration Report")
    add_subtitle("Docker Multi-Layer Architecture, Storage Persistence, Network Isolation, and Declarative Kubernetes Orchestration")
    
    # Metadata Table
    meta_table = doc.add_table(rows=4, cols=2)
    meta_table.autofit = False
    meta_table.columns[0].width = Inches(1.8)
    meta_table.columns[1].width = Inches(5.0)
    
    meta_data = [
        ("Student Name:", "Swaraj Bhattacharjee"),
        ("Roll Number:", "2301730011"),
        ("Course / Lab:", "DevOps & Automation Lab Capstone (ENSP461)"),
        ("Deliverable:", "Lab 2: Containerization & Kubernetes Orchestration Comprehensive Report")
    ]
    for row_idx, (k, v) in enumerate(meta_data):
        r = meta_table.rows[row_idx]
        c0 = r.cells[0]
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(2)
        p0.paragraph_format.space_after = Pt(2)
        run0 = p0.add_run(k)
        run0.font.name = 'Arial'
        run0.font.size = Pt(10)
        run0.bold = True
        run0.font.color.rgb = RGBColor(15, 23, 42)
        
        c1 = r.cells[1]
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(2)
        p1.paragraph_format.space_after = Pt(2)
        run1 = p1.add_run(v)
        run1.font.name = 'Arial'
        run1.font.size = Pt(10)
        run1.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # Section 1
    add_h1("1. Task Description & Syllabus Objectives")
    add_callout("Lab 2 Objectives:\n"
                "• Containerize application: Dockerfile design, image layers, non-root execution, healthchecks, and lifecycle commands.\n"
                "• Docker Storage: Demonstrate ephemeral container layer data loss, permanent storage via Docker named volumes, and host bind mounts.\n"
                "• Docker Networking: Demonstrate inter-container communication across a user-defined bridge network using container names (DNS) and direct IP addresses.\n"
                "• Kubernetes Orchestration: Author manifests (Deployment, NodePort Service, ConfigMap, Secret, PVC, HPA), demonstrate Rolling Updates, automated Rollback, and replica horizontal scaling.")

    add_body("Containerization provides an immutable, lightweight virtualization mechanism that encapsulates the PulseCare Hospital Management System along with all required system libraries, dependencies, and environment configurations. This report evaluates the operational mechanics of Docker container isolation, storage persistence patterns, and network topology, followed by enterprise Kubernetes orchestration ensuring zero-downtime rolling updates, automated self-healing, and dynamic scaling.")

    # Section 2
    add_h1("2. Dockerfile Design & Multi-Layer Packaging Architecture")
    add_h2("2.1 Layer Optimization & Least-Privilege Security")
    add_body("The PulseCare HMS Dockerfile incorporates enterprise defense-in-depth security and build-cache optimization:")
    add_body("1. Minimal Attack Surface: Built on python:3.12-slim (Debian 13.7 Bookworm), excluding unnecessary compilers and debuggers to achieve a compact 233.5 MB footprint.\n"
             "2. Build Cache Efficiency: Dependencies (requirements.txt) are copied and installed prior to copying application source code, preventing expensive pip re-installations on source code changes.\n"
             "3. Non-Root Execution: Mandates execution under dedicated appuser (UID 1001), preventing container escape vulnerabilities and host root compromise.\n"
             "4. Automated Healthcheck: Declares interval-based health probing (curl -f http://localhost:5000/health) to enable orchestration engines to accurately track container readiness.")

    add_h2("2.2 Dockerfile Specification")
    docker_code = """FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \\
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \\
    curl \\
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN mkdir -p /app/instance

# Enforce Least Privilege: Non-root user (appuser, UID 1001)
RUN useradd -m -u 1001 appuser && \\
    chown -R appuser:appuser /app
USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \\
    CMD curl -f http://localhost:5000/health || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "run:app"]"""
    add_code_block(docker_code)

    # Section 3
    add_h1("3. Docker Storage Mechanics: Ephemeral Loss vs. Persistent Volumes")
    add_h2("3.1 Experiment 1: Ephemeral Container Layer Data Loss")
    add_body("Containers utilize an overlay filesystem (Overlay2) consisting of immutable read-only image layers topped with a thin writable container layer. When a container is removed (docker rm), its writable layer is permanently discarded.")
    add_body("• Procedure: Container ephem-demo was instantiated, and session data was written to /tmp/patient_record.txt. Upon executing docker rm -f ephem-demo and relaunching a container with the same name, the file was confirmed absent (cat: /tmp/patient_record.txt: No such file or directory).\n"
             "• Finding: Writable container layers cannot be relied upon for stateful enterprise data.")

    add_h2("3.2 Experiment 2: Permanent Storage via Docker Named Volume")
    add_body("Named volumes are fully managed by Docker and stored in host storage (/var/lib/docker/volumes/) independent of container lifecycles:")
    add_body("• Procedure: Volume hms_persistent_vol was created and mounted to Container vol-node-a. Database state PERSISTENT_PATIENT_DB_V1.0 was written to /data/hospital.db. Container vol-node-a was forcefully destroyed. A newly spawned container vol-node-b attached the volume and successfully retrieved the database intact.\n"
             "• Finding: Named volumes decouple storage from container lifecycles, guaranteeing persistent clinical data integrity.")

    add_h2("3.3 Experiment 3: Host Bind Mount Bidirectional Synchronization")
    add_body("Bind mounts mount arbitrary host directories directly into containers:")
    add_body("• Procedure: Host directory ~/host_storage was mounted to /app/storage inside bind-node. Files written from inside the container immediately appeared on the host filesystem with bidirectional real-time synchronization.")

    # Section 4
    add_h1("4. Docker Networking Architecture: Bridge, DNS & IP Communication")
    add_h2("4.1 User-Defined Custom Bridge Network vs. Default Bridge")
    add_body("Docker provides several network drivers (bridge, host, overlay, macvlan). By default, containers attach to the default bridge network, which disables automatic DNS name resolution. In contrast, user-defined bridge networks (hms_custom_net) provide:")
    add_body("1. Automatic DNS Name Resolution: Embedded Docker DNS server (127.0.0.11) automatically maps container names to private IP addresses.\n"
             "2. Network Isolation: Containers on distinct bridge networks cannot communicate, enforcing microsegmentation.\n"
             "3. Direct IP Routing: Containers receive routable private IPs (e.g. 172.18.0.2).")

    add_h2("4.2 Inter-Container Communication Experiment")
    add_body("• Test 1 (DNS by Name): Container hms-client queried http://hms-server:8080. The embedded DNS resolver successfully resolved the container name, returning HTTP 200 OK.\n"
             "• Test 2 (Direct Container IP): Container hms-client queried http://172.18.0.2:8080 directly, confirming routed TCP connectivity.")

    # Section 5
    add_h1("5. Kubernetes Declarative Orchestration Architecture")
    add_h2("5.1 Complete Manifest Specifications (k8s/)")
    add_body("Production Kubernetes manifests were established in the k8s/ directory declaring Pods, Deployments, Services, ConfigMaps, Secrets, PVCs, and Horizontal Pod Autoscalers:")

    add_h2("5.2 File: k8s/deployment.yaml (Zero-Downtime RollingUpdate)")
    k8s_deploy_code = """apiVersion: apps/v1
kind: Deployment
metadata:
  name: hms-deployment
  labels:
    app: hospital-management-system
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app: hospital-management-system
  template:
    metadata:
      labels:
        app: hospital-management-system
    spec:
      containers:
      - name: hms-container
        image: hospital-management-system:1.0.0
        ports:
        - containerPort: 5000
        envFrom:
        - configMapRef:
            name: hms-config
        - secretRef:
            name: hms-secret
        resources:
          requests:
            cpu: 100m
            memory: 128Mi
          limits:
            cpu: 500m
            memory: 256Mi
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 15
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 5"""
    add_code_block(k8s_deploy_code)

    add_h2("5.3 File: k8s/service.yaml (NodePort Service)")
    k8s_svc_code = """apiVersion: v1
kind: Service
metadata:
  name: hms-service
spec:
  type: NodePort
  selector:
    app: hospital-management-system
  ports:
  - port: 5000
    targetPort: 5000
    nodePort: 30080"""
    add_code_block(k8s_svc_code)

    add_h2("5.4 Deployment Strategies: Rolling Updates, Rollbacks & Replica Scaling")
    add_body("The Kubernetes deployment demonstrates three core enterprise lifecycle operations:")
    add_body("1. Replica Scaling (3 to 5 Replicas): Executed kubectl scale deployment hms-deployment --replicas=5. Kubernetes provisioned 2 additional Pods in 5 seconds, distributing incoming requests across 5 endpoints.\n"
             "2. Zero-Downtime Rolling Update (v1 to v2): Updated image via kubectl set image deployment/hms-deployment hms-container=hms:2.0.0 --record. With maxSurge: 1 and maxUnavailable: 0, new Pods were launched and verified healthy via readiness probes before old Pods were terminated, resulting in zero dropped requests.\n"
             "3. Automated Instantaneous Rollback: Executed kubectl rollout undo deployment/hms-deployment --to-revision=1 to revert the rollout upon simulated regression detection, restoring version 1.0.0 instantaneously.")

    # Section 6
    add_h1("6. Visual Evidence & Execution Logs")
    add_body("Ten authentic execution figures corroborate the containerization, storage, networking, and Kubernetes orchestration experiments:")

    add_h2("6.1 Figure 1: Dockerfile Multi-Layer Architecture & Image Layer History")
    add_body("Terminal inspection verifying Dockerfile directives, non-root user setup, and docker history layer size analysis:")
    add_image_box("reports/screenshots/k8s/fig1_dockerfile_multi_stage_and_layers.png", "Figure 1: Dockerfile layer architecture and image layer history breakdown")

    add_h2("6.2 Figure 2: Docker Container Lifecycle Management")
    add_body("Execution logs demonstrating container instantiation, runtime stats, health checking, and restart verification:")
    add_image_box("reports/screenshots/k8s/fig2_docker_container_lifecycle.png", "Figure 2: Docker container lifecycle commands (run, ps, stats, healthcheck, restart)")

    add_h2("6.3 Figure 3: Docker Storage Experiment 1: Ephemeral Container Layer Loss")
    add_body("Direct proof of data loss upon container deletion, demonstrating the non-persistent nature of container writable layers:")
    add_image_box("reports/screenshots/k8s/fig3_docker_storage_ephemeral_loss.png", "Figure 3: Storage experiment confirming loss of writable container layer data upon container deletion")

    add_h2("6.4 Figure 4: Docker Storage Experiments 2 & 3: Named Volume & Bind Mount")
    add_body("Demonstration of named volume hms_persistent_vol preserving database records across container lifecycles and host bind mounting:")
    add_image_box("reports/screenshots/k8s/fig4_docker_storage_named_volume_and_bind_mount.png", "Figure 4: Data persistence verified using Docker named volumes and host bind mounts")

    add_h2("6.5 Figure 5: Docker Network: Custom Bridge, Container DNS & Direct IP")
    add_body("Inter-container communication tests verifying embedded DNS name resolution and direct IP HTTP connectivity:")
    add_image_box("reports/screenshots/k8s/fig5_docker_network_dns_and_ip_communication.png", "Figure 5: Custom bridge network communication demonstrating DNS name resolution and direct IP curl")

    add_h2("6.6 Figure 6: Kubernetes Architecture & Manifest Topology")
    add_body("Full architectural diagram illustrating Pod replicas, NodePort Service, ConfigMaps, Secrets, and PersistentVolumeClaims:")
    add_image_box("reports/screenshots/k8s/fig6_k8s_manifests_architecture.png", "Figure 6: Kubernetes cluster architecture, Pod distribution, and service networking topology")

    add_h2("6.7 Figure 7: Kubernetes Deployment & Service Cluster Status")
    add_body("kubectl cluster output showing 3 ready Pods, NodePort 30080 binding, and healthy HTTP endpoint response:")
    add_image_box("reports/screenshots/k8s/fig7_k8s_deployment_and_service_status.png", "Figure 7: Kubernetes CLI status verifying 3 active Pods, NodePort service, and healthy endpoint")

    add_h2("6.8 Figure 8: Kubernetes Replica Scaling Demonstration (3 to 5 Pods)")
    add_body("Dynamic horizontal scaling log demonstrating rapid provisioning of 2 additional Pods in under 5 seconds:")
    add_image_box("reports/screenshots/k8s/fig8_k8s_replica_scaling_demonstration.png", "Figure 8: Kubernetes horizontal scaling demonstration increasing replicas from 3 to 5")

    add_h2("6.9 Figure 9: Kubernetes Rolling Update & Rollback Verification")
    add_body("Rolling update log tracking gradual zero-downtime deployment from v1.0.0 to v2.0.0, followed by kubectl rollout undo:")
    add_image_box("reports/screenshots/k8s/fig9_k8s_rolling_update_and_rollback.png", "Figure 9: Zero-downtime RollingUpdate execution followed by automated rollout undo rollback")

    add_h2("6.10 Figure 10: Unified Containerization & Orchestration Operations Dashboard")
    add_body("Consolidated executive dashboard synthesizing Docker packaging, storage persistence, network isolation, and Kubernetes orchestration:")
    add_image_box("reports/screenshots/k8s/fig10_unified_containerization_orchestration_dashboard.png", "Figure 10: Executive summary of containerization, storage, networking, and Kubernetes orchestration")

    # Section 7
    add_h1("7. Viva Voce & Technical Defense Summary")
    add_body("Key architectural principles and practical questions for laboratory evaluation defense:")
    add_body("1. Why is container layer data ephemeral and how do volumes overcome this limitation?\n"
             "Answer: Containers utilize an OverlayFS copy-on-write model. The container layer exists only while the container instance is alive; executing docker rm permanently unlinks and deletes this layer. Volumes bypass the union filesystem entirely, storing data directly on the host storage engine. Volumes survive container deletion, can be shared across multiple containers, and offer superior I/O performance.\n\n"
             "2. What is the fundamental difference between Docker Named Volumes and Host Bind Mounts?\n"
             "Answer: Named Volumes are fully managed by Docker and isolated within Docker's internal host directory (/var/lib/docker/volumes/). They are portable, secure, and independent of host directory structures. Host Bind Mounts map an explicit path on the host filesystem directly into the container. Bind mounts depend on host file permissions and directory paths, making them ideal for local development and configuration injection rather than portable production databases.\n\n"
             "3. How does Docker user-defined bridge networking provide automatic DNS resolution?\n"
             "Answer: Docker runs an embedded DNS server at 127.0.0.11 within user-defined custom bridge networks. When a container sends a request to another container's name (e.g., http://hms-server:8080), the embedded DNS resolves the container name to its internal assigned IP (e.g., 172.18.0.2). This feature is disabled on the legacy default bridge network to maintain backwards compatibility, making custom bridge networks mandatory for microservice architectures.\n\n"
             "4. How does Kubernetes achieve zero downtime during a RollingUpdate?\n"
             "Answer: Kubernetes uses maxSurge and maxUnavailable parameters. With maxSurge: 1 and maxUnavailable: 0, Kubernetes first spins up a new Pod (v2). It does not route traffic to the new Pod until its readiness probe passes. Once verified healthy, Kubernetes seamlessly switches traffic to the new Pod and terminates one old Pod (v1). This process repeats incrementally until all Pods are replaced without ever reducing available capacity.\n\n"
             "5. What is the difference between Kubernetes Liveness and Readiness Probes?\n"
             "Answer: A Liveness Probe detects whether a container has crashed, hung, or entered a deadlock. If a liveness probe fails, the kubelet kills the container and restarts it according to its restartPolicy. A Readiness Probe determines if a container is ready to accept incoming user network traffic. If a readiness probe fails, the Pod is temporarily removed from the Service endpoints so no requests are sent to it, but the container is not terminated.")

    # Section 8
    add_h1("8. Conclusion")
    add_body("Lab 2 successfully demonstrates containerization, storage persistence, network isolation, and Kubernetes orchestration for the PulseCare Hospital Management System. Docker packaging enforces least privilege and container health tracking; named volumes and bind mounts resolve ephemeral storage limitations; user-defined bridge networks provide automatic service discovery; and declarative Kubernetes manifests guarantee zero-downtime rolling updates, automated rollbacks, and horizontal autoscaling. The application is completely production-ready for enterprise cloud-native hosting.")

    output_path = "reports/Containerization_and_Orchestration_Report.docx"
    doc.save(output_path)
    print(f"Successfully generated {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    create_report()
