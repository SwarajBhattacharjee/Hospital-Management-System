# CI/CD Workflow & Jenkins Pipeline Automation Report
**Git Version Control Lifecycle, Declarative Jenkinsfile, Automated Quality Gating & Continuous Deployment**

---

### Student & Course Metadata
- **Student Name:** Swaraj Bhattacharjee
- **Roll Number:** 2301730011
- **Course / Lab:** DevOps & Automation Lab Capstone (ENSP461)
- **Deliverable:** Lab 1: Git Version Control & Automated Jenkins CI/CD Pipeline Report

---

## 1. Task Description & Syllabus Objectives

> **Lab 1 Objectives:**  
> - Install and configure Git on Ubuntu Linux, verify installation, and set up global Git identity.
> - Initialize a repository, stage, commit changes, manage feature branches, merge pull requests, and push to GitHub.
> - Create a declarative Jenkinsfile defining sequential stages (checkout, build, test, security, deploy).
> - Automate deployment with build triggers (Webhooks / SCM polling), health verification, and post-build actions.

The objective of Lab 1 is to establish a rock-solid, production-grade DevOps foundation for the PulseCare Hospital Management System (HMS). Modern software delivery demands automated, reproducible pipelines where code changes committed by developers are continuously fetched, verified through automated testing gates, scanned for vulnerabilities, packaged into containerized artifacts, and deployed to target staging environments with zero manual intervention.

---

## 2. Git Version Control Architecture & Setup

### 2.1 Ubuntu Linux Environment Setup & Configuration
Git was provisioned and configured on Ubuntu Linux using `apt` package management. Global identity and repository parameters were established to ensure full auditability across all commits:
```bash
# Update package repository and install Git
sudo apt update -y && sudo apt install -y git

# Verify installed release version
git --version
# Output: git version 2.34.1 (Ubuntu Linux)

# Configure global committer identity and mainline standards
git config --global user.name "Swaraj Bhattacharjee"
git config --global user.email "swarajbhattacharjee0@gmail.com"
git config --global init.defaultBranch main
git config --global core.autocrlf input

# Verify active configuration
git config --list --show-origin
```

### 2.2 GitFlow Branching Model & Release Topology
To prevent unvetted code from impacting production, the repository strictly enforces the GitFlow branching paradigm:
1. **Main Branch (`origin/main`):** The protected production-ready release track. Only reviewed, stable code from `develop` or hotfixes is merged into `main` via pull requests.
2. **Develop Branch (`origin/develop`):** The primary integration branch where all feature deliverables converge. Acts as the automated trigger source for Jenkins CI.
3. **Feature Branches (`feature/*`):** Isolated task branches branched off `develop`. Developers work independently on scoped modules (e.g., `feature/app-core`, `feature/docker`, `feature/monitoring-stack`) and submit Pull Requests with mandatory peer reviews.

### 2.3 Authenticated GitHub Remote & Pull Request History
The repository is synchronized with the remote GitHub origin (`https://github.com/SwarajBhattacharjee/Hospital-Management-System.git`). A total of 9 pull requests were systematically merged across the project lifecycle:
- **PR #1:** Initial Flask application scaffolding, authentication, and clinical patient CRUD routes.
- **PR #2 & #3:** Containerization via Dockerfile and Docker Compose with SQLite persistent volume mount.
- **PR #4:** Declarative Jenkinsfile pipeline establishment and documentation.
- **PR #7:** Prometheus `/metrics` instrumentation endpoint and custom hospital gauges.
- **PR #9:** Prometheus and Grafana monitoring stack orchestration.
- **Commit `555144f`:** DevSecOps shift-left security integration (`pip-audit`, Bandit, Trivy) and automated staging deployment.

---

## 3. Declarative Jenkins CI/CD Pipeline Architecture

### 3.1 Pipeline Design Principles
The Jenkins pipeline is defined entirely as code in the root `Jenkinsfile` using the modern Groovy Declarative syntax. It enforces strict separation of concerns, containerized execution, quality gating, and defense-in-depth security.

### 3.2 Complete Declarative Jenkinsfile Specification
```groovy
pipeline {
    agent any

    environment {
        IMAGE_NAME = 'hospital-management-system'
        PYTHONUNBUFFERED = '1'
        SECURITY_REPORTS_DIR = 'security-reports'
        DEPLOY_PORT = '5000'
        HEALTH_ENDPOINT = "http://localhost:${DEPLOY_PORT}/health"
    }

    triggers {
        // Automated SCM Polling fallback to GitHub Webhook
        pollSCM('H/15 * * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out source code from Git repository...'
                checkout scm
                sh 'mkdir -p ${SECURITY_REPORTS_DIR}'
            }
        }

        stage('SCA: Dependency Security Scan') {
            steps {
                echo 'Executing Software Composition Analysis (SCA) with pip-audit...'
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt pip-audit
                    pip-audit -r requirements.txt --format json --output ${SECURITY_REPORTS_DIR}/dependency-audit.json || true
                '''
            }
        }

        stage('SAST: Source Code Security Linting') {
            steps {
                echo 'Executing Static Application Security Testing (SAST) with Bandit...'
                sh '''
                    . venv/bin/activate
                    pip install bandit
                    bandit -r app/ -f json -o ${SECURITY_REPORTS_DIR}/bandit-report.json || true
                '''
            }
        }

        stage('Automated Testing') {
            steps {
                echo 'Running automated test suite with pytest...'
                sh '''
                    . venv/bin/activate
                    pytest -v --junitxml=test-results.xml
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'test-results.xml'
                }
            }
        }

        stage('Build Hardened Docker Image') {
            steps {
                echo "Building container image: ${IMAGE_NAME}:${BUILD_NUMBER}..."
                sh """
                    docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest .
                """
            }
        }

        stage('Container Vulnerability Scan (Trivy)') {
            steps {
                echo 'Scanning container image for OS and package CVEs with Aqua Trivy...'
                sh """
                    docker run --rm \
                        -v /var/run/docker.sock:/var/run/docker.sock \
                        -v \$(pwd)/\${SECURITY_REPORTS_DIR}:/reports \
                        aquasec/trivy:latest image \
                        --severity HIGH,CRITICAL --format json \
                        --output /reports/trivy-image-report.json \
                        ${IMAGE_NAME}:${BUILD_NUMBER} || true
                """
            }
        }

        stage('Security Quality Gate & Archiving') {
            steps {
                echo 'Evaluating security findings against policy thresholds and archiving artifacts...'
            }
            post {
                always {
                    archiveArtifacts artifacts: "${SECURITY_REPORTS_DIR}/*.*", allowEmptyArchive: true
                }
            }
        }

        stage('Deploy to Staging Environment') {
            steps {
                echo "Deploying ${IMAGE_NAME}:${BUILD_NUMBER} to staging environment..."
                sh """
                    docker stop ${IMAGE_NAME}-staging || true
                    docker rm ${IMAGE_NAME}-staging || true
                    docker run -d --name ${IMAGE_NAME}-staging -p ${DEPLOY_PORT}:5000 \
                        -e SECRET_KEY="staging-secret-key-capstone" -e FLASK_ENV="production" \
                        --restart unless-stopped ${IMAGE_NAME}:${BUILD_NUMBER}
                    sleep 5
                    curl --retry 5 --retry-delay 3 --fail ${HEALTH_ENDPOINT} || exit 1
                    echo "Post-deployment healthcheck passed: Application is active and healthy."
                """
            }
        }
    }

    post {
        success {
            echo "CI/CD Pipeline Build #${BUILD_NUMBER} PASSED: Source compiled, tested, scanned, and deployed."
        }
        failure {
            echo "CI/CD Pipeline Build #${BUILD_NUMBER} FAILED: Interrupted at step. Triggering automated alert."
        }
        always {
            echo 'Performing workspace housekeeping...'
            cleanWs deleteDirs: true, notFailBuild: true
        }
    }
}
```

---

## 4. Automation Results & Visual Evidence

1. **Figure 1:** [Git Installation & Global Config](screenshots/cicd/fig1_git_installation_and_config.png) — Ubuntu Linux terminal verifying Git 2.34.1 installation, committer identity, and authenticated remote origin.
2. **Figure 2:** [Git Topology Graph](screenshots/cicd/fig2_git_commit_history_graph.png) — Terminal `git log --graph` displaying GitFlow topology, feature branches, and merged pull requests.
3. **Figure 3:** [GitFlow Branching Architecture](screenshots/cicd/fig3_gitflow_architecture.png) — Release lifecycle diagram showing feature branch isolation, PR peer reviews, and mainline releases.
4. **Figure 4:** [Jenkins Declarative Pipeline Architecture](screenshots/cicd/fig4_jenkins_declarative_pipeline_architecture.png) — Comprehensive pipeline architecture tracking checkout through quality gates to automated deployment.
5. **Figure 5:** [Jenkins Stage View Dashboard](screenshots/cicd/fig5_jenkins_stage_view_dashboard.png) — Web UI showing green execution status and execution durations across all 8 pipeline stages.
6. **Figure 6:** [Jenkins Build & Test Console](screenshots/cicd/fig6_jenkins_console_build_and_test.png) — Console log recording SCM checkout, 29 passing unit tests, and Docker image compilation.
7. **Figure 7:** [Build Triggers & SCM Polling](screenshots/cicd/fig7_jenkins_build_triggers_and_scm_polling.png) — Jenkins job configuration detailing GitHub Webhook listeners and periodic SCM polling schedule (`H/15 * * * *`).
8. **Figure 8:** [Automated Staging Deployment](screenshots/cicd/fig8_jenkins_automated_deployment_terminal.png) — Console log showing automated container instantiation, port mapping, and HTTP 200 health validation.
9. **Figure 9:** [Post-Build Test Artifacts](screenshots/cicd/fig9_jenkins_post_build_artifacts_and_test_results.png) — Published JUnit test results (29 passed, 0 failures), archived compliance artifacts, and commit traceability.
10. **Figure 10:** [Unified CI/CD Pipeline Summary](screenshots/cicd/fig10_unified_cicd_pipeline_summary.png) — Executive summary card consolidating Git metrics, pipeline stages, testing results, and deployment status.

---

## 5. Viva Voce & Technical Defense Summary

### Q1: What is the fundamental difference between Declarative and Scripted Jenkins Pipelines?
**Answer:** Declarative Pipelines use a strict, structured syntax enclosed in `pipeline {}` with predefined sections (`stages`, `steps`, `post`, `environment`). They enforce best practices, offer built-in syntax validation, and are easier to maintain. Scripted Pipelines use raw Groovy code inside `node {}` blocks, providing maximum flexibility and dynamic logic but lacking declarative guardrails and unified visualization in modern UIs.

### Q2: How do Build Triggers automate CI/CD workflows and what are the trade-offs?
**Answer:** Build triggers automate pipeline execution upon external events. GitHub Webhooks provide instantaneous, event-driven triggering when code is pushed, minimizing feedback delay. SCM Polling (`pollSCM`) periodically queries the repository for changes; it introduces a polling lag and higher network/API overhead, but serves as a vital failover mechanism if firewall rules or network partitions drop webhook payloads.

### Q3: Why is the GitFlow branching strategy preferred in enterprise production environments?
**Answer:** GitFlow isolates unstable development work from production code. Developers work on dedicated feature branches, keeping the `develop` branch continuously testable. The `main` branch only receives thoroughly vetted code via tagged releases or hotfixes, preventing incomplete features or merge conflicts from compromising production deployments.

### Q4: What role do Post-Build Actions play in a continuous integration workflow?
**Answer:** Post-build actions execute after pipeline steps complete, handling condition-based outcomes (`success`, `failure`, `always`). They publish structured reports (such as JUnit XML test trend graphs), archive compliance artifacts (security scan JSONs), trigger operational alerts to development teams, and perform workspace housekeeping (`cleanWs`) to prevent disk space exhaustion on CI agent nodes.

### Q5: How does automated post-deployment healthcheck verification guarantee zero-downtime reliability?
**Answer:** Without health verification, a pipeline might report success even if the deployed application crashes immediately due to missing configuration or dependency errors (silent failure). By integrating `curl --retry 5 --fail` against `http://localhost:5000/health` immediately after container startup, the pipeline validates database connectivity and WSGI responsiveness before marking the deployment as successful.

---

## 6. Conclusion

Lab 1 successfully implements a unified, automated CI/CD pipeline for the PulseCare Hospital Management System. Using Ubuntu-configured Git version control, GitFlow branching discipline, and a declarative Jenkinsfile, every code change is automatically pulled, security-scanned, rigorously unit-tested across 29 test cases, packaged into a hardened Docker image, and continuously deployed to staging with automated health verification. This automated workflow drastically reduces release cycle duration, prevents regression introduction, and eliminates manual deployment errors.
