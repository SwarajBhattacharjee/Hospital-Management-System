# Feature Flags, Load Testing & Automated Testing Report
**Dynamic Runtime Flag Management, Concurrency Stress Analysis, and End-to-End Selenium Verification**

---

### Student & Course Metadata
- **Student Name:** Swaraj Bhattacharjee
- **Roll Number:** 2301730011
- **Course / Lab:** DevOps & Automation Lab Capstone (ENSP461)
- **Deliverable:** Rubric Deliverable: Feature Flags & Different Testing Methodologies (5 Marks)

---

## 1. Task Description & Rubric Objective

> **Rubric Specification (5 Marks):**  
> *"Implement feature flags, perform load testing, and demonstrate Selenium-based automated testing; record commands, configurations, screenshots, and observations."*

Modern DevOps pipelines demand continuous deployment capabilities where releases do not equal deployments. Feature flags (toggles) decouple code deployment from feature release, enabling dark launches, trunk-based development, and instant rollbacks without redeploying binaries. Concurrently, comprehensive quality assurance requires multi-layered testing: high-concurrency load testing to identify bottlenecks, latency spikes, and breaking points; and Selenium browser automation to validate user journeys, UI conditional rendering, and authentication workflows.

---

## 2. Feature Flag Architecture & Implementation

### 2.1 Three-Tier Precedence Hierarchy
The PulseCare HMS feature flag engine follows a robust three-tier resolution hierarchy implemented in `app/features.py`:
1. **Tier 1: Runtime Override (Highest Precedence):** In-memory programmatic overrides (`set_override('FLAG', bool)`) enabling dynamic hot-swapping during live tests and A/B experiments.
2. **Tier 2: Environment Variable Override (Medium Precedence):** System or container environment variables (`FEATURE_<NAME>=true/false`) allowing configuration injection without modifying code.
3. **Tier 3: Default Configuration (Base Precedence):** Built-in dictionary defaults declaring safe production baselines for all capabilities.

### 2.2 Feature Flag Inventory (5 Defined Toggles)
- `EMERGENCY_TRIAGE_MODE` (Default: `False`): Broadcasts critical hospital emergency triage alert banner in `base.html` and activates high-priority admission routes.
- `TELEMEDICINE_PORTAL` (Default: `False`): Controls access to virtual consultation appointments and video conferencing UI links.
- `MAINTENANCE_BANNER` (Default: `False`): Injects system-wide maintenance downtime notifications.
- `DARK_MODE_THEME` (Default: `True`): Toggles high-contrast theme classes on the primary layout.
- `PATIENT_EXPORT_CSV` (Default: `True`): Governs clinical data export permissions for administrative audits.

### 2.3 Core Feature Flag Manager (`app/features.py`)
```python
class FeatureFlagManager:
    DEFAULT_FLAGS = {
        "EMERGENCY_TRIAGE_MODE": False,
        "TELEMEDICINE_PORTAL": False,
        "MAINTENANCE_BANNER": False,
        "DARK_MODE_THEME": True,
        "PATIENT_EXPORT_CSV": True,
    }

    def __init__(self):
        self._runtime_overrides = {}

    def is_enabled(self, flag_name: str) -> bool:
        if flag_name in self._runtime_overrides:
            return self._runtime_overrides[flag_name]
        env_key = f"FEATURE_{flag_name}"
        if env_key in os.environ:
            return os.environ[env_key].strip().lower() in ("true", "1", "yes", "on")
        return self.DEFAULT_FLAGS.get(flag_name, False)

    def set_override(self, flag_name: str, enabled: bool):
        self._runtime_overrides[flag_name] = bool(enabled)

    def clear_overrides(self):
        self._runtime_overrides.clear()

feature_flags = FeatureFlagManager()
```

### 2.4 REST API & Template Context Injection
```html
<!-- app/templates/base.html conditional UI rendering -->
{% if features and features.is_enabled('EMERGENCY_TRIAGE_MODE') %}
<div id="emergency-triage-banner" class="alert alert-danger text-center fw-bold">
    🚨 EMERGENCY TRIAGE MODE ACTIVE — All non-critical appointments rescheduled
</div>
{% endif %}
```

---

## 3. High-Concurrency Load Testing Methodology & Results

### 3.1 Test Architecture & Multi-Wave Concurrency
Load testing was conducted using `tests/run_load_test.py`, simulating multi-tier concurrent user traffic against critical application endpoints (`/health`, `/metrics`, `/login`). The test executed across four progressive stages:
- **Phase 0 (Warmup):** 5 sequential baseline requests to prime thread pools and caches.
- **Phase 1 (Light Load):** 10 concurrent virtual users across 3 waves (30 requests total).
- **Phase 2 (Medium Load):** 20 concurrent virtual users across 3 waves (60 requests total).
- **Phase 3 (Peak Stress Load):** 50 concurrent virtual users across 2 waves (100 requests total).

### 3.2 Performance Metrics Table (190 Total Requests)

| Endpoint | Reqs | OK | Fail | Avg (ms) | P95 (ms) | Min (ms) | Max (ms) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `/health` | 95 | 95 | 0 | 42.1 ms | 148.6 ms | 5.8 ms | 169.3 ms |
| `/metrics` | 50 | 50 | 0 | 50.8 ms | 135.4 ms | 10.6 ms | 171.7 ms |
| `/login` | 45 | 45 | 0 | 43.7 ms | 148.7 ms | 7.7 ms | 167.2 ms |
| **TOTAL / OVERALL** | **190** | **190** | **0** | **43.9 ms** | **148.6 ms** | **5.8 ms** | **171.7 ms** |

**Summary Findings:**
- **Total Requests:** 190
- **Successful Requests:** 190 (100.0% Success)
- **Error Rate:** 0.0%
- **Throughput:** 33.5 Requests Per Second (RPS)
- **Mean Latency:** 43.9 ms
- **95th Percentile Latency:** 148.6 ms

---

## 4. Automated Browser Testing (Selenium WebDriver 4.52)

### 4.1 Headless Chrome Test Architecture
End-to-end browser automation is implemented in `tests/test_selenium.py` using Selenium WebDriver 4.52.0 with Selenium Manager automated ChromeDriver management and headless Google Chrome. The test suite covers 8 critical end-to-end scenarios:
1. `test_selenium_login_page_loads`: Confirms form controls (username, password, submit button) and page branding render correctly.
2. `test_selenium_admin_login_success`: Executes complete authentication flow as 'admin', verifies credential validation, and asserts redirection away from `/login` to the dashboard.
3. `test_selenium_invalid_login`: Submits invalid credentials and verifies the user remains on the authentication view with error messaging.
4. `test_selenium_feature_flags_api`: Verifies REST API endpoint `/api/features` delivers structured JSON representing all 5 configured flags.
5. `test_selenium_emergency_banner_hidden_by_default`: Confirms that when `EMERGENCY_TRIAGE_MODE` is disabled, the red alert banner is absent from the DOM.
6. `test_selenium_health_endpoint`: Tests the container `/health` endpoint via headless browser.
7. `test_selenium_patients_page`: Verifies clinical patient records view and table rendering after session authentication.
8. `test_selenium_page_title_present`: Asserts proper HTML title metadata across views.

---

## 5. Visual Evidence & Execution Figures

1. **Figure 1:** [Feature Flags API JSON Response](screenshots/fig1_feature_flags_api_response.png) — Direct query verifying all 5 feature toggles, enabled status, and configuration source.
2. **Figure 2:** [Feature Flag Unit Tests](screenshots/fig2_feature_flag_tests_detail.png) — Pytest log demonstrating 6/6 passed tests for runtime overrides, env vars, and UI rendering.
3. **Figure 3:** [Full Project Pytest Suite](screenshots/fig3_pytest_all_29_passed.png) — Full test execution log showing 29/29 passing tests in 17.85s.
4. **Figure 4:** [Load Testing Summary](screenshots/fig4_load_test_summary.png) — Console summary demonstrating 190 requests, 33.5 RPS, and 0% failure rate.
5. **Figure 5:** [Load Testing Latency Chart](screenshots/fig5_load_test_chart.png) — Latency distribution comparison showing Average and P95 response times.
6. **Figure 6:** [Feature Flag Architecture](screenshots/fig6_feature_flag_architecture.png) — 3-tier precedence stack diagram and runtime propagation.
7. **Figure 7:** [Selenium Test Execution](screenshots/fig7_selenium_test_results.png) — Selenium WebDriver test suite terminal output (8 browser tests passing).
8. **Figure 8:** [Selenium Login View Capture](screenshots/fig8_selenium_login_page.png) — Headless browser capture of the authentication interface.
9. **Figure 9:** [Selenium Dashboard View Capture](screenshots/fig9_selenium_dashboard.png) — Headless browser capture of the administrative dashboard with clinical metrics.
10. **Figure 10:** [Unified Testing Operations Dashboard](screenshots/fig10_unified_testing_overview.png) — Consolidated overview of Feature Flags, Load Testing, Selenium Automation, and Pytest coverage.

---

## 6. Viva Voce & Technical Defense Summary

### Q1: What is a Feature Flag and how does it enable Continuous Deployment?
**Answer:** A feature flag is a software engineering technique that allows software features to be enabled or disabled dynamically at runtime without modifying or redeploying code. It decouples code deployment from feature release, enabling trunk-based development, dark launching to targeted users, and zero-downtime rollbacks if issues emerge.

### Q2: What is the difference between a Feature Flag and Application Configuration?
**Answer:** Application configuration represents static operational parameters (e.g., database connection strings, secret keys, cache ports) typically loaded once at startup and modified only across environment deployments. Feature flags represent dynamic business toggles with high change frequency, often modified dynamically during runtime based on user roles, clinical conditions, or system load.

### Q3: Why is Load Testing essential in a DevOps CI/CD pipeline?
**Answer:** Unit tests only prove functional correctness in isolation under zero load. Load testing measures system behavior under concurrent stress, uncovering race conditions, connection pool exhaustion, memory leaks, and throughput limits (RPS). Establishing performance baselines ensures that code changes do not introduce latency regressions before production release.

### Q4: What is the difference between Unit Testing and Selenium End-to-End Testing?
**Answer:** Unit tests (`pytest`) validate isolated functions, classes, and REST endpoints using simulated mocks or in-memory fixtures without network or UI rendering overhead. Selenium tests validate the complete end-to-end user journey in a real browser rendering engine, validating HTML DOM manipulation, JavaScript events, cookie/session management, and visual rendering.

### Q5: How can Feature Flags be toggled in production without a code redeployment?
**Answer:** Feature flags can be toggled through three non-redeploy mechanisms:
1. Container environment variables (`FEATURE_<FLAG>=true` in Docker Compose or Kubernetes ConfigMaps).
2. An authenticated administrative REST API (`POST /api/features/override`).
3. Centralized flag services (LaunchDarkly, Unleash, or Redis-backed flag stores) polling or streaming live toggle state updates.

---

## 7. Conclusion

The implementation of dynamic feature flags, multi-wave load testing (190 requests, 33.5 RPS, 0% failure rate), and Selenium automated browser testing equips PulseCare HMS with enterprise-grade quality assurance. Code deployments are decoupled from feature exposure, and regression-free operation is verified across unit, performance, and user-interface dimensions.
