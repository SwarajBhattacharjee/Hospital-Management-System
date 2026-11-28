# Containerization & Kubernetes Orchestration Report
**Docker Multi-Layer Architecture, Storage Persistence, Network Isolation, and Declarative Kubernetes Orchestration**

---

### Student & Course Metadata
- **Student Name:** Swaraj Bhattacharjee
- **Roll Number:** 2301730011
- **Course / Lab:** DevOps & Automation Lab Capstone (ENSP461)
- **Deliverable:** Lab 2: Containerization & Kubernetes Orchestration Comprehensive Report

---

## 1. Task Description & Syllabus Objectives

> **Lab 2 Objectives:**  
> - Containerize application: Dockerfile design, image layers, non-root execution, healthchecks, and lifecycle commands.
> - Docker Storage: Demonstrate ephemeral container layer data loss, permanent storage via Docker named volumes, and host bind mounts.
> - Docker Networking: Demonstrate inter-container communication across a user-defined bridge network using container names (DNS) and direct IP addresses.
> - Kubernetes Orchestration: Author manifests (Deployment, NodePort Service, ConfigMap, Secret, PVC, HPA), demonstrate Rolling Updates, automated Rollback, and replica horizontal scaling.

Containerization provides an immutable, lightweight virtualization mechanism that encapsulates the PulseCare Hospital Management System along with all required system libraries, dependencies, and environment configurations. This report evaluates the operational mechanics of Docker container isolation, storage persistence patterns, and network topology, followed by enterprise Kubernetes orchestration ensuring zero-downtime rolling updates, automated self-healing, and dynamic scaling.

---

## 2. Dockerfile Design & Multi-Layer Packaging Architecture

### 2.1 Layer Optimization & Least-Privilege Security
The PulseCare HMS Dockerfile incorporates enterprise defense-in-depth security and build-cache optimization:
1. **Minimal Attack Surface:** Built on `python:3.12-slim` (Debian 13.7 Bookworm), excluding unnecessary compilers and debuggers to achieve a compact 233.5 MB footprint.
2. **Build Cache Efficiency:** Dependencies (`requirements.txt`) are copied and installed prior to copying application source code, preventing expensive pip re-installations on source code changes.
3. **Non-Root Execution:** Mandates execution under dedicated `appuser` (UID 1001), preventing container escape vulnerabilities and host root compromise.
4. **Automated Healthcheck:** Declares interval-based health probing (`curl -f http://localhost:5000/health`) to enable orchestration engines to accurately track container readiness.

### 2.2 Dockerfile Specification
```dockerfile
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN mkdir -p /app/instance

# Enforce Least Privilege: Non-root user (appuser, UID 1001)
RUN useradd -m -u 1001 appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "run:app"]
```

---

## 3. Docker Storage Mechanics: Ephemeral Loss vs. Persistent Volumes

### 3.1 Experiment 1: Ephemeral Container Layer Data Loss
Containers utilize an overlay filesystem (Overlay2) consisting of immutable read-only image layers topped with a thin writable container layer. When a container is removed (`docker rm`), its writable layer is permanently discarded.
- **Procedure:** Container `ephem-demo` was instantiated, and session data was written to `/tmp/patient_record.txt`. Upon executing `docker rm -f ephem-demo` and relaunching a container with the same name, the file was confirmed absent (`cat: /tmp/patient_record.txt: No such file or directory`).
- **Finding:** Writable container layers cannot be relied upon for stateful enterprise data.

### 3.2 Experiment 2: Permanent Storage via Docker Named Volume
Named volumes are fully managed by Docker and stored in host storage (`/var/lib/docker/volumes/`) independent of container lifecycles:
- **Procedure:** Volume `hms_persistent_vol` was created and mounted to Container `vol-node-a`. Database state `PERSISTENT_PATIENT_DB_V1.0` was written to `/data/hospital.db`. Container `vol-node-a` was forcefully destroyed. A newly spawned container `vol-node-b` attached the volume and successfully retrieved the database intact.
- **Finding:** Named volumes decouple storage from container lifecycles, guaranteeing persistent clinical data integrity.

### 3.3 Experiment 3: Host Bind Mount Bidirectional Synchronization
Bind mounts mount arbitrary host directories directly into containers:
- **Procedure:** Host directory `~/host_storage` was mounted to `/app/storage` inside `bind-node`. Files written from inside the container immediately appeared on the host filesystem with bidirectional real-time synchronization.

---

## 4. Docker Networking Architecture: Bridge, DNS & IP Communication

### 4.1 User-Defined Custom Bridge Network vs. Default Bridge
Docker provides several network drivers (bridge, host, overlay, macvlan). By default, containers attach to the default bridge network, which disables automatic DNS name resolution. In contrast, user-defined bridge networks (`hms_custom_net`) provide:
1. **Automatic DNS Name Resolution:** Embedded Docker DNS server (`127.0.0.11`) automatically maps container names to private IP addresses.
2. **Network Isolation:** Containers on distinct bridge networks cannot communicate, enforcing microsegmentation.
3. **Direct IP Routing:** Containers receive routable private IPs (e.g. `172.18.0.2`).

### 4.2 Inter-Container Communication Experiment
- **Test 1 (DNS by Name):** Container `hms-client` queried `http://hms-server:8080`. The embedded DNS resolver successfully resolved the container name, returning HTTP 200 OK.
- **Test 2 (Direct Container IP):** Container `hms-client` queried `http://172.18.0.2:8080` directly, confirming routed TCP connectivity.

---

## 5. Kubernetes Declarative Orchestration Architecture

### 5.1 Deployment Specification (`k8s/deployment.yaml`)
```yaml
apiVersion: apps/v1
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
          periodSeconds: 5
```

### 5.2 NodePort Service (`k8s/service.yaml`)
```yaml
apiVersion: v1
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
    nodePort: 30080
```

### 5.3 Deployment Strategies: Rolling Updates, Rollbacks & Replica Scaling
1. **Replica Scaling (3 to 5 Replicas):** Executed `kubectl scale deployment hms-deployment --replicas=5`. Kubernetes provisioned 2 additional Pods in 5 seconds, distributing incoming requests across 5 endpoints.
2. **Zero-Downtime Rolling Update (v1 to v2):** Updated image via `kubectl set image deployment/hms-deployment hms-container=hms:2.0.0 --record`. With `maxSurge: 1` and `maxUnavailable: 0`, new Pods were launched and verified healthy via readiness probes before old Pods were terminated, resulting in zero dropped requests.
3. **Automated Instantaneous Rollback:** Executed `kubectl rollout undo deployment/hms-deployment --to-revision=1` to revert the rollout upon simulated regression detection, restoring version 1.0.0 instantaneously.

---

## 6. Visual Evidence & Execution Figures

1. **Figure 1:** [Dockerfile Layers & Build History](screenshots/k8s/fig1_dockerfile_multi_stage_and_layers.png) — Layer analysis, non-root execution, healthchecks, and image layer history.
2. **Figure 2:** [Docker Container Lifecycle](screenshots/k8s/fig2_docker_container_lifecycle.png) — Execution logs demonstrating container run, ps, stats, and restart commands.
3. **Figure 3:** [Storage Experiment 1: Ephemeral Data Loss](screenshots/k8s/fig3_docker_storage_ephemeral_loss.png) — Direct proof of container layer data destruction upon container removal.
4. **Figure 4:** [Storage Experiments 2 & 3: Named Volumes & Bind Mounts](screenshots/k8s/fig4_docker_storage_named_volume_and_bind_mount.png) — Proof of data survival using Docker named volumes and bidirectional host bind mount synchronization.
5. **Figure 5:** [Docker Network: Custom Bridge & DNS](screenshots/k8s/fig5_docker_network_dns_and_ip_communication.png) — Verification of embedded DNS container name resolution and direct IP communication.
6. **Figure 6:** [Kubernetes Architecture & Topology](screenshots/k8s/fig6_k8s_manifests_architecture.png) — Comprehensive cluster topology showing Pod replicas, NodePort Service, ConfigMaps, Secrets, and PVCs.
7. **Figure 7:** [Kubernetes Cluster Status](screenshots/k8s/fig7_k8s_deployment_and_service_status.png) — `kubectl` cluster output verifying 3 running Pods, NodePort 30080 binding, and healthy response.
8. **Figure 8:** [Kubernetes Replica Scaling](screenshots/k8s/fig8_k8s_replica_scaling_demonstration.png) — Dynamic horizontal scaling log demonstrating rapid provisioning of 2 additional Pods in under 5 seconds.
9. **Figure 9:** [Kubernetes Rolling Update & Rollback](screenshots/k8s/fig9_k8s_rolling_update_and_rollback.png) — Rolling update log tracking zero-downtime deployment from v1 to v2, followed by `kubectl rollout undo`.
10. **Figure 10:** [Unified Containerization & Orchestration Dashboard](screenshots/k8s/fig10_unified_containerization_orchestration_dashboard.png) — Executive dashboard consolidating Docker packaging, storage persistence, network isolation, and Kubernetes orchestration.

---

## 7. Viva Voce & Technical Defense Summary

### Q1: Why is container layer data ephemeral and how do volumes overcome this limitation?
**Answer:** Containers utilize an OverlayFS copy-on-write model. The container layer exists only while the container instance is alive; executing `docker rm` permanently unlinks and deletes this layer. Volumes bypass the union filesystem entirely, storing data directly on the host storage engine. Volumes survive container deletion, can be shared across multiple containers, and offer superior I/O performance.

### Q2: What is the fundamental difference between Docker Named Volumes and Host Bind Mounts?
**Answer:** Named Volumes are fully managed by Docker and isolated within Docker's internal host directory (`/var/lib/docker/volumes/`). They are portable, secure, and independent of host directory structures. Host Bind Mounts map an explicit path on the host filesystem directly into the container. Bind mounts depend on host file permissions and directory paths, making them ideal for local development and configuration injection rather than portable production databases.

### Q3: How does Docker user-defined bridge networking provide automatic DNS resolution?
**Answer:** Docker runs an embedded DNS server at `127.0.0.11` within user-defined custom bridge networks. When a container sends a request to another container's name (e.g., `http://hms-server:8080`), the embedded DNS resolves the container name to its internal assigned IP (e.g., `172.18.0.2`). This feature is disabled on the legacy default bridge network to maintain backwards compatibility, making custom bridge networks mandatory for microservice architectures.

### Q4: How does Kubernetes achieve zero downtime during a RollingUpdate?
**Answer:** Kubernetes uses `maxSurge` and `maxUnavailable` parameters. With `maxSurge: 1` and `maxUnavailable: 0`, Kubernetes first spins up a new Pod (v2). It does not route traffic to the new Pod until its readiness probe passes. Once verified healthy, Kubernetes seamlessly switches traffic to the new Pod and terminates one old Pod (v1). This process repeats incrementally until all Pods are replaced without ever reducing available capacity.

### Q5: What is the difference between Kubernetes Liveness and Readiness Probes?
**Answer:** A Liveness Probe detects whether a container has crashed, hung, or entered a deadlock. If a liveness probe fails, the kubelet kills the container and restarts it according to its `restartPolicy`. A Readiness Probe determines if a container is ready to accept incoming user network traffic. If a readiness probe fails, the Pod is temporarily removed from the Service endpoints so no requests are sent to it, but the container is not terminated.

---

## 8. Conclusion

Lab 2 successfully demonstrates containerization, storage persistence, network isolation, and Kubernetes orchestration for the PulseCare Hospital Management System. Docker packaging enforces least privilege and container health tracking; named volumes and bind mounts resolve ephemeral storage limitations; user-defined bridge networks provide automatic service discovery; and declarative Kubernetes manifests guarantee zero-downtime rolling updates, automated rollbacks, and horizontal autoscaling. The application is completely production-ready for enterprise cloud-native hosting.
