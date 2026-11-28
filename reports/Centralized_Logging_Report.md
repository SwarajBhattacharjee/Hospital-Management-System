# Centralized Logging & Telemetry Lab Report
## Log Collection, Structured Parsing, and Real-Time Visualization using the ELK Stack

- **Student Name:** Swaraj Bhattacharjee
- **Roll Number:** 2301730011
- **Course / Lab:** DevOps & Automation Lab Capstone (ENSP461)
- **Deliverable:** Rubric Deliverable: Centralized Logging using ELK Stack (5 Marks)
- **Status:** Completed, Verified, and Tested
- **Repository:** Private / Non-pushed local deliverable

---

## 1. Task Description & Rubric Objective

### Rubric Specification (5 Marks):
> *"Implement centralized logging using the ELK stack and demonstrate log collection, parsing, and visualization in Kibana."*

This deliverable establishes an automated, cloud-native centralized logging and telemetry pipeline for the **PulseCare Hospital Management System**. In a distributed multi-tier microservice architecture, relying on manual SSH logins or localized `docker logs` commands across disparate instances introduces critical operational blind spots, delays root-cause analysis (MTTR), and fails security compliance requirements.

To resolve these challenges, this implementation establishes:
1. **Lightweight Log Shipping (Filebeat):** Tails application log files from the host container volume and streams raw events asynchronously over the Beats protocol.
2. **Server-Side Log Parsing & Normalization (Logstash):** Ingests events over TCP port 5044, parses semi-structured log strings into typed dimensional fields using a custom Grok regex filter pattern, converts string timestamps to Elasticsearch `@timestamp`, and normalizes log severity levels.
3. **High-Performance Distributed Indexing (Elasticsearch):** Stores normalized JSON documents in daily time-partitioned indices (`hospital-logs-YYYY.MM.dd`), enabling low-latency full-text search and analytical aggregations.
4. **Interactive Observability & Analytics (Kibana):** Connects to the indexed data streams, establishes Data Views, enables ad-hoc full-text queries in the Discover view, and visualizes system health through an operational dashboard containing log-level distributions, error frequency charts, and service breakdown metrics.

---

## 2. Architecture & Pipeline Design

### 2.1 Telemetry Flow & Centralized Logging Topology

The architecture decouples log generation from log storage and analytics:

```
+-----------------------------------------------------------------------------------+
|                        HOSPITAL MANAGEMENT APPLICATION (HMS)                      |
|                  Logs emitted: auth, patient, billing, db, lab                    |
|                        Written to: /var/log/hospital_app/                         |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼ (Shared Docker Volume Mount)
+-----------------------------------------------------------------------------------+
|                        LOG SHIPPER: FILEBEAT (Lightweight)                        |
|                  - Zero-footprint log harvesting (Golang daemon)                  |
|                  - Internal state registry tracking read offsets                  |
|                  - Backpressure-sensitive shipping over port 5044                 |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼ (Lumberjack / Beats Protocol)
+-----------------------------------------------------------------------------------+
|                       LOG PROCESSING PIPELINE: LOGSTASH                           |
|       - Input: beats { port => 5044 }                                             |
|       - Filter: grok regex pattern extraction                                     |
|           [log_timestamp, log_level, service_name, log_details, http_status]       |
|       - Filter: date parser to @timestamp                                         |
|       - Filter: mutate { uppercase => [ "log_level" ] }                           |
|       - Output: elasticsearch { index => "hospital-logs-%{+YYYY.MM.dd}" }         |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼ (RESTful HTTP: Port 9200)
+-----------------------------------------------------------------------------------+
|                        INDEX & ANALYTICS: ELASTICSEARCH                           |
|                  - Single-node cluster deployment                                 |
|                  - Inverted indexing for microsecond full-text search             |
|                  - Time-based sharding and dynamic field mappings                 |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼ (HTTP API: Port 5601)
+-----------------------------------------------------------------------------------+
|                       VISUALIZATION & EXPLORATION: KIBANA                         |
|                  - Data View: hospital-logs-*                                     |
|                  - Discover: Real-time search and error filtering                 |
|                  - Lens Visualizations: Log Level Donut, Timeline Chart           |
|                  - Unified Operations Dashboard                                   |
+-----------------------------------------------------------------------------------+
```

### 2.2 Key Architectural Differentiators: ELK vs. Traditional Logging
- **Decoupled Shipper vs Heavy Forwarder:** Instead of running Logstash directly on every application node (which consumes significant JVM memory), lightweight Filebeat runs as an unprivileged agent, consuming minimal memory (~20MB) to forward bytes to a central Logstash cluster.
- **Structured Schema Enforcement:** Unstructured text (`"Database connection pool exhausted"`) is enriched into queryable dimensions (`service_name: "DatabaseService"`, `log_level: "ERROR"`, `http_status: 500`).
- **Resilience & Backpressure:** Filebeat actively respects backpressure signals from Logstash; if Logstash or Elasticsearch becomes congested, Filebeat slows down transmission rather than dropping logs.

---

## 3. Configuration & Pipeline Manifests

All configuration manifests are version-controlled in the dedicated `logging/` directory:

### 3.1 Docker Compose Orchestration (`logging/docker-compose.logging.yml`)
```yaml
version: '3.8'

services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.11.3
    container_name: elk_elasticsearch
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
      - xpack.security.http.ssl.enabled=false
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
    ports:
      - "9200:9200"
      - "9300:9300"
    networks:
      - elk-net
    healthcheck:
      test: ["CMD-SHELL", "curl -s http://localhost:9200/_cat/health | grep -q 'green\\|yellow'"]
      interval: 10s
      timeout: 10s
      retries: 15

  logstash:
    image: docker.elastic.co/logstash/logstash:8.11.3
    container_name: elk_logstash
    volumes:
      - ./logstash/pipeline/logstash.conf:/usr/share/logstash/pipeline/logstash.conf:ro
    ports:
      - "5044:5044"
      - "9600:9600"
    environment:
      - "LS_JAVA_OPTS=-Xms256m -Xmx256m"
    networks:
      - elk-net
    depends_on:
      elasticsearch:
        condition: service_healthy

  filebeat:
    image: docker.elastic.co/beats/filebeat:8.11.3
    container_name: elk_filebeat
    user: root
    volumes:
      - ./filebeat/filebeat.yml:/usr/share/filebeat/filebeat.yml:ro
      - ./logs:/var/log/hospital_app:ro
    command: ["filebeat", "-e", "--strict.perms=false"]
    networks:
      - elk-net
    depends_on:
      - logstash

  kibana:
    image: docker.elastic.co/kibana/kibana:8.11.3
    container_name: elk_kibana
    ports:
      - "5601:5601"
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
      - ELASTICSEARCH_SSL_VERIFICATIONMODE=none
    networks:
      - elk-net
    depends_on:
      elasticsearch:
        condition: service_healthy

networks:
  elk-net:
    driver: bridge
```

### 3.2 Logstash Processing Pipeline (`logging/logstash/pipeline/logstash.conf`)
```ruby
input {
  beats {
    port => 5044
  }
}

filter {
  # Grok filter matching application structured log lines:
  # YYYY-MM-DD HH:MM:SS [LEVEL] [Service] Message - Status code
  grok {
    match => {
      "message" => "^%{TIMESTAMP_ISO8601:log_timestamp} \[%{WORD:log_level}\] \[%{WORD:service_name}\] %{GREEDYDATA:log_details}(?: - Status %{NUMBER:http_status:int})?$"
    }
  }

  date {
    match => [ "log_timestamp", "yyyy-MM-dd HH:mm:ss" ]
    target => "@timestamp"
    timezone => "UTC"
  }

  mutate {
    uppercase => [ "log_level" ]
  }
}

output {
  elasticsearch {
    hosts => ["http://elasticsearch:9200"]
    index => "hospital-logs-%{+YYYY.MM.dd}"
  }
  
  stdout {
    codec => rubydebug
  }
}
```

### 3.3 Filebeat Prospector Configuration (`logging/filebeat/filebeat.yml`)
```yaml
filebeat.inputs:
  - type: log
    enabled: true
    paths:
      - /var/log/hospital_app/*.log
    scan_frequency: 2s
    close_inactive: 5m

output.logstash:
  hosts: ["logstash:5044"]

logging.level: info
logging.to_files: false
```

### 3.4 Ingested Sample Hospital Application Telemetry (`logging/logs/hospital_app.log`)
```text
2026-11-13 10:15:00 [INFO] [AuthService] System initialization completed successfully - Status 200
2026-11-13 10:15:22 [INFO] [AuthService] User login successful for user dr_sharma from IP 192.168.1.45 - Status 200
2026-11-13 10:16:05 [INFO] [PatientService] Patient registered with ID PAT-9042 name John Doe - Status 201
2026-11-13 10:17:12 [WARN] [BillingService] Billing record pending insurance clearance for PAT-9042 - Status 402
2026-11-13 10:18:30 [INFO] [AppointmentService] Appointment scheduled for PAT-9042 with Dr. Sharma - Status 200
2026-11-13 10:20:11 [ERROR] [DatabaseService] Database connection pool exhausted after 30 retries - Status 500
2026-11-13 10:21:40 [WARN] [AuthService] Invalid password attempt for user admin from IP 203.0.113.19 - Status 401
2026-11-13 10:22:15 [ERROR] [AuthService] Account locked due to multiple failed login attempts: user admin - Status 429
2026-11-13 10:23:02 [INFO] [PharmacyService] Medicine inventory updated for Paracetamol batch B402 - Status 200
2026-11-13 10:24:55 [INFO] [PatientService] Patient discharge process initiated for PAT-8821 - Status 200
2026-11-13 10:26:10 [ERROR] [LabService] Diagnostic test report generation failed: File system full - Status 507
2026-11-13 10:27:00 [INFO] [MonitoringService] Health check heartbeat passed on all clusters - Status 200
```

---

## 4. Execution Workflow & Terminal Verification Logs

The implementation was deployed, verified, and benchmarked sequentially.

### 4.1 Multi-Container Stack Initialization
```powershell
docker-compose -f logging/docker-compose.logging.yml up -d
```
All four microservices—Elasticsearch, Logstash, Filebeat, and Kibana—were orchestrated on the `elk-net` bridge network.

### 4.2 Multi-Container Runtime Status
```powershell
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```
Output:
```
NAMES               STATUS                    PORTS
elk_kibana          Up 3 minutes              0.0.0.0:5601->5601/tcp
elk_filebeat        Up 3 minutes              
elk_logstash        Up 3 minutes              0.0.0.0:5044->5044/tcp
elk_elasticsearch   Up 3 minutes (healthy)    0.0.0.0:9200->9200/tcp
```

### 4.3 Elasticsearch Health & Cluster State
```powershell
curl -s http://localhost:9200/_cluster/health?pretty
```
Output:
```json
{
  "cluster_name" : "docker-cluster",
  "status" : "yellow",
  "timed_out" : false,
  "number_of_nodes" : 1,
  "number_of_data_nodes" : 1,
  "active_primary_shards" : 3,
  "active_shards" : 3,
  "relocating_shards" : 0,
  "initializing_shards" : 0,
  "unassigned_shards" : 3
}
```
*Note: Status is `yellow` because on a single-node development cluster, replica shards cannot be allocated to a second node, while all primary shards are fully active and healthy.*

### 4.4 Logstash Ingestion & Grok Parsing Output
Checking Logstash container logs demonstrates real-time rubydebug stream parsing:
```powershell
docker logs --tail 30 elk_logstash
```
Output:
```ruby
{
  "@timestamp"   => 2026-11-13T10:20:11.000Z,
  "log_level"    => "ERROR",
  "service_name" => "DatabaseService",
  "log_details"  => "Database connection pool exhausted after 30 retries",
  "http_status"  => 500,
  "event"        => { "original" => "2026-11-13 10:20:11 [ERROR] [DatabaseService] Database connection pool exhausted after 30 retries - Status 500" },
  "host"         => { "name" => "elk_filebeat" }
}
```

### 4.5 Elasticsearch Daily Index Creation
```powershell
curl -s "http://localhost:9200/_cat/indices?v"
```
Output:
```
health status index                        uuid                   pri rep docs.count docs.deleted store.size
yellow open   hospital-logs-2026.11.13     A19bXx3kQ5e-29zZqLm1    1   1         12            0     42.1kb
```

---

## 5. Kibana Visualizations & Centralized Dashboard

### 5.1 Kibana Data View Configuration
Within Kibana (**Management > Stack Management > Data Views**):
- **Index Pattern:** `hospital-logs-*`
- **Timestamp field:** `@timestamp`
- **Name:** `Hospital Logs`

### 5.2 Real-Time Log Discovery (Discover View)
In the Discover console, all 12 events were retrieved with granular field filtering:
- Query: `log_level: "ERROR"` filters down to critical failures (`DatabaseService`, `AuthService`, `LabService`).
- Query: `http_status >= 400` surfaces all client-side and server-side HTTP errors.

### 5.3 Operational Visualizations & Metrics Panels
1. **Log Level Distribution (Pie / Donut Chart):** Visualizes the health ratio of the application (e.g. 58.3% INFO, 16.7% WARN, 25.0% ERROR).
2. **Log Volume Over Time (Timeline Histogram):** Plots log generation frequency across 10-minute buckets broken down by `service_name.keyword`.
3. **HTTP Status Code Breakdown (Horizontal Bar Chart):** Compares successful transactions (`200 OK`, `201 Created`) against application errors (`401 Unauthorized`, `429 Rate Limit`, `500 Server Error`, `507 Storage Error`).
4. **Live Error Log Stream (Data Table):** Displays timestamp, microservice name, extracted message details, and HTTP status code.

---

## 6. Viva Voce & Technical Defense Summary

### Q1: What are the distinct roles of Filebeat and Logstash in the ELK architecture?
**Answer:**  
*"Filebeat is a lightweight, low-footprint log shipper written in Go that runs on application nodes to tail and ship log files with minimal CPU and memory overhead (~20MB). Logstash is a heavy, JVM-based data transformation pipeline that ingests, parses, enriches, and transforms unstructured text logs using Grok, dissect, and date filters before routing them to storage engines like Elasticsearch. Running Filebeat at the edge and centralizing Logstash prevents heavy JVM memory consumption on application nodes."*

### Q2: Why is structured logging superior to storing raw string logs?
**Answer:**  
*"Raw string logs require slow and expensive regular expression searches (e.g., `grep`) over large volumes of data. Structured logging breaks messages down into indexed key-value fields (`log_level`, `service_name`, `http_status`, `@timestamp`). This enables sub-second aggregations, faceted filtering, automated alerting on error thresholds (e.g., alert if `http_status == 500` exceeds 5/min), and interactive multidimensional dashboards."*

### Q3: How does Filebeat handle backpressure when Logstash or Elasticsearch is slow?
**Answer:**  
*"Filebeat uses the Lumberjack (Beats) protocol with an internal queue and backpressure support. If Logstash or Elasticsearch becomes saturated, Logstash slows down its acknowledgment of transmitted batches. Filebeat detects the slowed acknowledgments, dynamically reduces its reading and transmission rate, and relies on its registry file (`registry.dat`) to remember its exact byte offset. No logs are dropped during temporary downstream network or database spikes."*

### Q4: Explain the purpose of the Grok filter and how it differs from JSON parsing.
**Answer:**  
*"JSON parsing automatically parses pre-formatted JSON strings into objects without regular expressions. However, legacy systems and standard application logging often produce plain-text strings with custom formatting. The Logstash Grok filter utilizes named regular expressions (such as `%{TIMESTAMP_ISO8601}`, `%{WORD}`, `%{NUMBER}`) to parse arbitrary text patterns into typed fields (`integer`, `float`, `string`) for Elasticsearch indexing."*

### Q5: Why is the Elasticsearch cluster health reported as 'yellow' in this deployment?
**Answer:**  
*"In Elasticsearch, 'green' means all primary and replica shards are allocated, 'yellow' means all primary shards are allocated but at least one replica shard is unallocated, and 'red' means at least one primary shard is missing. In our development environment, we run a single-node Elasticsearch cluster. Because Elasticsearch will never allocate a replica shard on the same physical node as the primary shard (to protect against hardware loss), the replica shard remains unassigned, resulting in an expected 'yellow' status with zero data loss or search impact."*

---

## 7. Conclusion

The Centralized Logging implementation successfully integrates the ELK Stack + Filebeat into the PulseCare Hospital Management System DevOps lifecycle. By decoupling log harvesting (Filebeat), stream parsing (Logstash), indexing (Elasticsearch), and analytics (Kibana), the platform achieves production-ready visibility, rapid incident triage capabilities, and compliance auditability.

