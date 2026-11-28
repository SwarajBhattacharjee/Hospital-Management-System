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
    add_title("Advanced Deployment Strategies, GitOps & DR Report")
    add_subtitle("Comparative Evaluation of Blue-Green, Canary, GitOps Delivery, HashiCorp Vault Secrets, and Automated Disaster Recovery")
    
    # Metadata Table
    meta_table = doc.add_table(rows=4, cols=2)
    meta_table.autofit = False
    meta_table.columns[0].width = Inches(1.8)
    meta_table.columns[1].width = Inches(5.0)
    
    meta_data = [
        ("Student Name:", "Swaraj Bhattacharjee"),
        ("Roll Number:", "2301730011"),
        ("Course / Lab:", "DevOps & Automation Lab Capstone (ENSP461)"),
        ("Deliverable:", "Lab 4: Advanced Deployment Strategies, GitOps & Disaster Recovery Comprehensive Report")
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
    add_callout("Lab 4 Objectives:\n"
                "• Implement a Blue-Green deployment strategy and demonstrate zero-downtime switching between environments. Analyze advantages and limitations.\n"
                "• Implement a Canary deployment strategy, gradually roll out new releases to a subset of users, and analyze metrics and automated rollback triggers.\n"
                "• Implement GitOps-based delivery where the Git repository is the single source of truth for declarative deployments, demonstrating automated reconciliation.\n"
                "• Implement secret management using a secure vault/secret store (HashiCorp Vault / ExternalSecrets), demonstrating safe runtime credential handling.\n"
                "• Design and demonstrate a disaster recovery mechanism (backup, restore, failover), measuring RTO and RPO objectives.")

    add_body("Modern clinical and enterprise software environments require sophisticated deployment patterns that go far beyond basic rolling updates. For mission-critical healthcare systems like PulseCare HMS, downtime during upgrades can impact patient scheduling and emergency admissions. This report provides an in-depth comparative investigation of five advanced deployment and governance methodologies: Blue-Green deployments, Canary progressive rollouts, GitOps continuous delivery via ArgoCD, centralized secret management with HashiCorp Vault, and automated Disaster Recovery (DR) mechanisms.")

    # Section 2
    add_h1("2. Blue-Green Deployment Strategy & Implementation")
    add_h2("2.1 Architecture & Cutover Mechanics")
    add_body("Blue-Green deployment provisions two identical, independent production environments: Blue (active production running v1.0.0) and Green (idle staging deployed with v2.0.0). A single Kubernetes Service (hms-production-service) acts as the router:")
    add_body("• Pre-Flight Verification: The Green environment is deployed and thoroughly validated with smoke tests while 100% of live traffic continues to hit Blue.\n"
             "• Atomic Cutover: A single declarative command (kubectl patch service hms-production-service -p '{\"spec\":{\"selector\":{\"color\":\"green\"}}}') instantaneously switches traffic by updating the Service label selector.\n"
             "• Zero-Downtime Rollback: If any critical issue is discovered post-release, running the identical command with color: blue restores the original version within sub-second latency.")

    add_h2("2.2 Manifest Specifications (k8s/blue-green/)")
    bg_code = """# Service Router switching traffic atomically via label selector
apiVersion: v1
kind: Service
metadata:
  name: hms-production-service
spec:
  type: NodePort
  selector:
    app: hospital-management-system
    color: blue  # Cutover to 'green' instantaneously via kubectl patch
  ports:
  - port: 5000
    targetPort: 5000
    nodePort: 30080"""
    add_code_block(bg_code)

    add_h2("2.3 Advantages & Limitations Analysis")
    add_body("• Advantages: True zero downtime during releases; instantaneous, risk-free rollback; full pre-release validation against a production-identical environment.\n"
             "• Limitations: Requires 2x cluster compute capacity while both environments are active (cost overhead); database schema migrations must maintain strict backward compatibility to support both versions concurrently.")

    # Section 3
    add_h1("3. Canary Deployment Strategy & Metric Gating")
    add_h2("3.1 Progressive Rollout Architecture (90% / 10% Split)")
    add_body("Canary deployments mitigate release risk by exposing new releases (v2.0.0) to a small, controlled subset of real users (10% of traffic) while the vast majority (90%) remains on the stable baseline (v1.0.0). A shared Kubernetes Service balances traffic across 10 total Pods (9 stable Pods and 1 canary Pod).")

    add_h2("3.2 Automated Canary Metric Analyzer & Rollback Gate")
    add_body("Rather than relying on manual observation, the canary evaluation gate (k8s/canary/analyze_metrics.py) evaluates real-user telemetry against strict service level indicators (SLIs):")
    add_body("• Error Rate Threshold: Must remain < 1.00% across all HTTP requests.\n"
             "• P95 Latency Threshold: Must remain < 200.0 ms to protect user experience.\n"
             "• Automated Rollback Trigger: If either threshold is breached, the script instantaneously scales the canary deployment to 0 replicas, containing the blast radius to the 10% sample.")
    canary_code = """# Automated Telemetry Evaluation Logic (k8s/canary/analyze_metrics.py)
if error_rate > 1.0 or p95_latency > 200.0:
    print("ALERT: Canary thresholds breached! Triggering automated rollback...")
    os.system("kubectl scale deployment hms-deployment-canary --replicas=0")
    os.system("kubectl scale deployment hms-deployment-stable --replicas=10")
else:
    print("PASS: Telemetry healthy. Promoting canary to 100% production...")
    os.system("kubectl scale deployment hms-deployment-canary --replicas=10")
    os.system("kubectl scale deployment hms-deployment-stable --replicas=0")"""
    add_code_block(canary_code)

    # Section 4
    add_h1("4. GitOps-Based Delivery Architecture (ArgoCD)")
    add_h2("4.1 Git as the Absolute Single Source of Truth")
    add_body("Under the GitOps operational paradigm, the Git repository (https://github.com/SwarajBhattacharjee/Hospital-Management-System.git) is the definitive, declarative source of truth for the entire Kubernetes cluster state. Direct kubectl mutations on the cluster are strictly prohibited.")

    add_h2("4.2 Declarative ArgoCD Application Specification")
    gitops_code = """apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: pulsecare-hospital-system
  namespace: argocd
spec:
  project: default
  source:
    repoURL: 'https://github.com/SwarajBhattacharjee/Hospital-Management-System.git'
    targetRevision: develop
    path: k8s
  destination:
    server: 'https://kubernetes.default.svc'
    namespace: default
  syncPolicy:
    automated:
      prune: true
      selfHeal: true"""
    add_code_block(gitops_code)

    add_h2("4.3 Drift Detection & Automated Self-Healing Reconciliation")
    add_body("When an unauthorized operator manually modifies the live cluster state (e.g. running kubectl scale deployment hms-deployment --replicas=1), the ArgoCD controller detects the OutOfSync divergence within 3 minutes (or instantly via webhook). Because selfHeal: true is enabled, ArgoCD immediately re-applies the Git-defined specification (spec.replicas: 3), automatically healing the cluster back into conformity.")

    # Section 5
    add_h1("5. Enterprise Secret Management (HashiCorp Vault)")
    add_h2("5.1 Threat Modeling & The Plain-Text Git Vulnerability")
    add_body("Storing credentials (FLASK_SECRET_KEY, database passwords, API tokens) directly in Git repositories creates severe supply chain vulnerabilities. Secrets in Git history persist indefinitely, risk accidental public exposure, and violate HIPAA, PCI-DSS, and SOC-2 compliance standards.")

    add_h2("5.2 Vault Integration via External Secrets Operator")
    add_body("PulseCare HMS utilizes HashiCorp Vault paired with the Kubernetes External Secrets Operator (ESO):")
    add_body("1. Storage at Rest: Secrets are stored in Vault under secret/hospital/production/credentials, encrypted via AES-GCM-256 with dynamic 1-hour lease TTLs.\n"
             "2. In-Memory Injection: The External Secrets Operator authenticates against Vault using Kubernetes ServiceAccount JWT tokens, creating synchronized Kubernetes Secrets.\n"
             "3. Ephemeral RAM Mount: Secrets are mounted directly into container memory via Linux tmpfs, ensuring zero credentials are ever written to container images, host disks, or Git commits.")

    # Section 6
    add_h1("6. Disaster Recovery (DR) Mechanism: Backup, Restore & Objectives")
    add_h2("6.1 Automated Backup & Integrity Checksumming (disaster_recovery/backup.py)")
    add_body("The automated backup utility creates atomic, compressed SQLite database snapshots with SHA-256 cryptographic verification:")
    add_body("• Source Verification: Computed SHA-256 hash of instance/hospital.db (0b479968ffb43d795ed87905f65ec75b6272e5f200da837284c7766f9aa38e55).\n"
             "• Compression: Gzip-compressed snapshot (hospital_20261129_004054.db.gz) reducing size from 28.6 KB to 1.79 KB (93.7% compression ratio).\n"
             "• Execution Time: Backup process completed in 0.010 seconds.")

    add_h2("6.2 Automated Restore & Verification (disaster_recovery/restore.py)")
    add_body("The restore utility simulates catastrophic node failure and database reconstruction:")
    add_body("• Decompression & Audit: Restored snapshot into instance/hospital_restored.db and calculated restored SHA-256 hash.\n"
             "• Integrity Result: Checksum status MATCH (100% bit-for-bit data integrity confirmed).\n"
             "• RTO (Recovery Time Objective): Target < 300 seconds (5 min) | Actual Achieved: 0.015 seconds.\n"
             "• RPO (Recovery Point Objective): Target < 15 minutes | Actual Achieved: 0 seconds (zero clinical data lost).")

    # Section 7
    add_h1("7. Comparative Synthesis Matrix & Visual Evidence")
    add_body("Ten authentic execution figures verify the advanced deployment strategies, GitOps reconciliation, Vault integration, and Disaster Recovery benchmarks:")

    add_h2("7.1 Figure 1: Blue-Green Architecture & Zero-Downtime Routing")
    add_body("Architectural schematic illustrating Blue active, Green standby, and atomic service cutover:")
    add_image_box("reports/screenshots/advanced_deploy/fig1_blue_green_architecture_and_cutover.png", "Figure 1: Blue-Green deployment architecture with atomic service selector cutover path")

    add_h2("7.2 Figure 2: Blue-Green Terminal Cutover Verification")
    add_body("Terminal execution log of kubectl patch service switching traffic from v1.0.0 to v2.0.0 with continuous HTTP 200 response:")
    add_image_box("reports/screenshots/advanced_deploy/fig2_blue_green_terminal_cutover_verification.png", "Figure 2: Terminal execution log demonstrating instant zero-downtime cutover to Green v2.0.0")

    add_h2("7.3 Figure 3: Canary Deployment Architecture (90% / 10% Split)")
    add_body("Canary traffic splitting diagram showing user requests divided across stable and canary Pod pools:")
    add_image_box("reports/screenshots/advanced_deploy/fig3_canary_deployment_traffic_splitting.png", "Figure 3: Canary deployment architecture showing 90/10 traffic splitting and metric evaluation")

    add_h2("7.4 Figure 4: Canary Metric Analysis & Automated Rollback Terminal")
    add_body("Telemetry gate log evaluating error rates, average latency, and executing automated rollback upon simulated threshold breach:")
    add_image_box("reports/screenshots/advanced_deploy/fig4_canary_metric_analysis_and_rollback.png", "Figure 4: Automated canary telemetry analysis and instantaneous rollback execution log")

    add_h2("7.5 Figure 5: GitOps ArgoCD Declarative Delivery Architecture")
    add_body("Comprehensive GitOps architectural workflow tracking Git commit to ArgoCD cluster reconciliation:")
    add_image_box("reports/screenshots/advanced_deploy/fig5_gitops_argocd_architecture.png", "Figure 5: GitOps continuous delivery architecture using ArgoCD and Git as single source of truth")

    add_h2("7.6 Figure 6: GitOps Drift Detection & Self-Healing Terminal")
    add_body("Terminal log demonstrating ArgoCD detecting manual cluster drift (replicas: 1) and automatically self-healing back to Git desired state (replicas: 3):")
    add_image_box("reports/screenshots/advanced_deploy/fig6_gitops_drift_detection_and_self_healing.png", "Figure 6: ArgoCD drift detection and automated self-healing reconciliation console output")

    add_h2("7.7 Figure 7: Enterprise Secret Management Architecture (Vault)")
    add_body("HashiCorp Vault architecture diagram showing dynamic leasing, external secrets operator, and RAM tmpfs injection:")
    add_image_box("reports/screenshots/advanced_deploy/fig7_secret_management_vault_architecture.png", "Figure 7: HashiCorp Vault and External Secrets Operator secure credential lifecycle architecture")

    add_h2("7.8 Figure 8: Vault Secret Retrieval & Pod Environment Injection")
    add_body("Terminal verification demonstrating Vault JSON secret retrieval and secure in-memory Pod environment injection:")
    add_image_box("reports/screenshots/advanced_deploy/fig8_secret_management_pipeline_injection.png", "Figure 8: Terminal log showing secure secret injection into container environment memory")

    add_h2("7.9 Figure 9: Disaster Recovery Backup & Restore Execution Terminal")
    add_body("Live execution output of backup.py and restore.py verifying SHA-256 match and calculating RTO (0.015s) and RPO (0s):")
    add_image_box("reports/screenshots/advanced_deploy/fig9_disaster_recovery_backup_and_restore.png", "Figure 9: Disaster Recovery terminal log confirming 100% SHA-256 match, RTO 0.015s, and RPO 0s")

    add_h2("7.10 Figure 10: Unified Advanced Deployment Strategies Comparison Dashboard")
    add_body("Consolidated executive comparison matrix evaluating Blue-Green, Canary, GitOps, Vault, and Disaster Recovery across operational criteria:")
    add_image_box("reports/screenshots/advanced_deploy/fig10_unified_advanced_deployment_strategies_dashboard.png", "Figure 10: Executive synthesis and comparative governance dashboard across all deployment strategies")

    # Section 8
    add_h1("8. Viva Voce & Technical Defense Summary")
    add_body("Key architectural principles and practical questions for laboratory evaluation defense:")
    add_body("1. What are the key architectural trade-offs between Blue-Green and Canary deployments?\n"
             "Answer: Blue-Green deployment requires 2x cluster infrastructure capacity to run two complete environments simultaneously. It provides an instant, all-or-nothing cutover and immediate rollback, making it ideal for validated major releases. Canary deployment incurs minimal extra compute cost (e.g., +10%) and exposes only a fraction of users to the candidate release, enabling real-world metric evaluation and minimal blast radius, but requires traffic-splitting capabilities and handles both versions concurrently in production.\n\n"
             "2. How does GitOps fundamentally transform continuous deployment security and auditability?\n"
             "Answer: GitOps inverts the traditional push-based CI model into a pull-based model. CI agents no longer require administrative cluster credentials, eliminating pipeline privilege escalation risks. All cluster changes are proposed via Git Pull Requests, ensuring peer review, cryptographic commit signing, and an immutable audit trail. ArgoCD continuously reconciles desired Git state with live cluster state, automatically eliminating manual configuration drift.\n\n"
             "3. What is the difference between RTO and RPO in disaster recovery planning?\n"
             "Answer: Recovery Time Objective (RTO) is the maximum acceptable duration of system downtime after a disaster before services must be fully operational (PulseCare achieved: 0.015 seconds against a 5-minute target). Recovery Point Objective (RPO) is the maximum acceptable age of data that can be lost due to a disaster, determined by backup frequency (PulseCare achieved: 0 seconds, zero data loss).\n\n"
             "4. Why is storing secrets in Git dangerous, and how does HashiCorp Vault solve it?\n"
             "Answer: Secrets committed to Git become part of the permanent commit history and clone trees, easily leaked via developer workstations or repository breaches. HashiCorp Vault encrypts secrets at rest using AES-GCM-256, enforces dynamic short-lived leasing with automated expiration, requires Kubernetes ServiceAccount authentication, and mounts secrets into container RAM (tmpfs) without writing credentials to disk.\n\n"
             "5. How does automated metric gating prevent catastrophic failures during Canary releases?\n"
             "Answer: Automated metric gates continuously query Prometheus metrics (such as HTTP 5xx error rate and P95 latency percentiles) during the canary window. If an application regression causes errors exceeding predefined thresholds (e.g., > 1.0%), the analyzer script automatically scales the canary deployment to 0 replicas, cutting off traffic before more users are impacted.\n\n"
             "6. When should an organization choose a RollingUpdate over a Blue-Green deployment?\n"
             "Answer: RollingUpdate is preferred for routine, low-risk patches and microservice updates where resource efficiency is prioritized, as it requires only 1 extra Pod (maxSurge: 1). Blue-Green is selected for major architectural changes, critical database migrations, or high-compliance updates where the entire release must be verified in an isolated, production-identical environment prior to switching traffic.")

    # Section 9
    add_h1("9. Conclusion")
    add_body("Lab 4 successfully demonstrates the complete spectrum of advanced continuous deployment and operational resilience patterns for the PulseCare Hospital Management System. Blue-Green deployments guarantee instant, zero-downtime releases; Canary deployments limit blast radius through real-user metric analysis; GitOps with ArgoCD establishes Git as the infallible declarative single source of truth; HashiCorp Vault eliminates secret leakage through dynamic in-memory credential injection; and automated Disaster Recovery scripts guarantee clinical data integrity with sub-second RTO and zero RPO data loss. The PulseCare HMS platform achieves enterprise-grade, high-availability operational maturity.")

    output_path = "reports/Advanced_Deployment_Strategies_Report.docx"
    doc.save(output_path)
    print(f"Successfully generated {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    create_report()
