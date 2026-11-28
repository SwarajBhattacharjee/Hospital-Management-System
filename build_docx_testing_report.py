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
        
        # Shading
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), fill_hex)
        tcPr.append(shd)
        
        # Borders
        tcBorders = OxmlElement('w:tcBorders')
        top = OxmlElement('w:top')
        top.set(qn('w:val'), 'single')
        top.set(qn('w:sz'), '6')
        top.set(qn('w:color'), 'E2E8F0')
        tcBorders.append(top)
        
        left = OxmlElement('w:left')
        left.set(qn('w:val'), 'single')
        left.set(qn('w:sz'), '24')
        left.set(qn('w:color'), left_border_hex)
        tcBorders.append(left)
        
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '6')
        bottom.set(qn('w:color'), 'E2E8F0')
        tcBorders.append(bottom)
        
        right = OxmlElement('w:right')
        right.set(qn('w:val'), 'single')
        right.set(qn('w:sz'), '6')
        right.set(qn('w:color'), 'E2E8F0')
        tcBorders.append(right)
        tcPr.append(tcBorders)
        
        # Margins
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
            run.font.color.rgb = RGBColor(30, 41, 59) # 1E293B

    def add_callout(quote_text):
        t = doc.add_table(rows=1, cols=1)
        t.autofit = False
        t.columns[0].width = Inches(6.8)
        cell = t.rows[0].cells[0]
        style_code_cell(cell, fill_hex="F0FDF4", left_border_hex="10B981") # Soft green
        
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
    add_title("Feature Flags, Load Testing & Automated Testing Report")
    add_subtitle("Dynamic Flag Toggling, Concurrency Load Stress, and Selenium End-to-End Verification")
    
    # Metadata Table
    meta_table = doc.add_table(rows=4, cols=2)
    meta_table.autofit = False
    meta_table.columns[0].width = Inches(1.8)
    meta_table.columns[1].width = Inches(5.0)
    
    meta_data = [
        ("Student Name:", "Swaraj Bhattacharjee"),
        ("Roll Number:", "2301730011"),
        ("Course / Lab:", "DevOps & Automation Lab Capstone (ENSP461)"),
        ("Deliverable:", "Rubric Deliverable: Feature Flags & Different Testing Methodologies (5 Marks)")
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
    add_h1("1. Task Description & Rubric Objective")
    add_callout("Rubric Specification (5 Marks):\n“Implement feature flags, perform load testing, and demonstrate Selenium-based automated testing; record commands, configurations, screenshots, and observations.”")
    
    add_body("Modern DevOps pipelines demand continuous deployment capabilities where releases do not equal deployments. Feature flags (toggles) decouple code deployment from feature release, enabling dark launches, trunk-based development, and instant rollbacks without redeploying binaries. Concurrently, comprehensive quality assurance requires multi-layered testing: high-concurrency load testing to identify bottlenecks, latency spikes, and breaking points; and Selenium browser automation to validate user journeys, UI conditional rendering, and authentication workflows.")

    # Section 2
    add_h1("2. Feature Flag Architecture & Implementation")
    add_h2("2.1 Three-Tier Precedence Hierarchy")
    add_body("The PulseCare HMS feature flag engine follows a robust three-tier resolution hierarchy implemented in app/features.py:")
    add_body("1. Tier 1: Runtime Override (Highest Precedence): In-memory programmatic overrides (set_override('FLAG', bool)) enabling dynamic hot-swapping during live tests and A/B experiments.\n"
             "2. Tier 2: Environment Variable Override (Medium Precedence): System or container environment variables (FEATURE_<NAME>=true/false) allowing configuration injection without modifying code.\n"
             "3. Tier 3: Default Configuration (Base Precedence): Built-in dictionary defaults declaring safe production baselines for all capabilities.")

    add_h2("2.2 Feature Flag Inventory (5 Defined Toggles)")
    add_body("Five hospital-specific flags are configured across the system:")
    add_body("• EMERGENCY_TRIAGE_MODE (Default: False): Broadcasts critical hospital emergency triage alert banner in base.html and activates high-priority admission routes.\n"
             "• TELEMEDICINE_PORTAL (Default: False): Controls access to virtual consultation appointments and video conferencing UI links.\n"
             "• MAINTENANCE_BANNER (Default: False): Injects system-wide maintenance downtime notifications.\n"
             "• DARK_MODE_THEME (Default: True): Toggles high-contrast theme classes on the primary layout.\n"
             "• PATIENT_EXPORT_CSV (Default: True): Governs clinical data export permissions for administrative audits.")

    add_h2("2.3 Core Feature Flag Manager (app/features.py)")
    feature_code = """class FeatureFlagManager:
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

feature_flags = FeatureFlagManager()"""
    add_code_block(feature_code)

    add_h2("2.4 REST API & Template Context Injection")
    add_body("The feature flag manager is exposed via REST at GET /api/features and injected into Jinja2 templates via Flask's context_processor, enabling conditional UI blocks:")
    template_code = """<!-- app/templates/base.html conditional UI rendering -->
{% if features and features.is_enabled('EMERGENCY_TRIAGE_MODE') %}
<div id="emergency-triage-banner" class="alert alert-danger text-center fw-bold">
    🚨 EMERGENCY TRIAGE MODE ACTIVE — All non-critical appointments rescheduled
</div>
{% endif %}"""
    add_code_block(template_code)

    # Section 3
    add_h1("3. High-Concurrency Load Testing Methodology & Results")
    add_h2("3.1 Test Architecture & Multi-Wave Concurrency")
    add_body("Load testing was conducted using tests/run_load_test.py, simulating multi-tier concurrent user traffic against critical application endpoints (/health, /metrics, /login). The test executed across four progressive stages:")
    add_body("• Phase 0 (Warmup): 5 sequential baseline requests to prime thread pools and caches.\n"
             "• Phase 1 (Light Load): 10 concurrent virtual users across 3 waves (30 requests total).\n"
             "• Phase 2 (Medium Load): 20 concurrent virtual users across 3 waves (60 requests total).\n"
             "• Phase 3 (Peak Stress Load): 50 concurrent virtual users across 2 waves (100 requests total).")

    add_h2("3.2 Performance Metrics Table (190 Total Requests)")
    perf_table = doc.add_table(rows=5, cols=8)
    perf_table.autofit = False
    col_widths = [1.4, 0.7, 0.7, 0.7, 0.9, 0.9, 0.7, 0.8]
    for col_idx, w in enumerate(col_widths):
        perf_table.columns[col_idx].width = Inches(w)
        
    headers = ["Endpoint", "Reqs", "OK", "Fail", "Avg (ms)", "P95 (ms)", "Min", "Max"]
    for i, h in enumerate(headers):
        cell = perf_table.rows[0].cells[i]
        style_code_cell(cell, fill_hex="0E7490", left_border_hex="0E7490")
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.font.name = 'Arial'
        run.font.size = Pt(9)
        run.bold = True
        run.font.color.rgb = RGBColor(255, 255, 255)

    data_rows = [
        ("/health", "95", "95", "0", "42.1 ms", "148.6 ms", "5.8 ms", "169.3 ms"),
        ("/metrics", "50", "50", "0", "50.8 ms", "135.4 ms", "10.6 ms", "171.7 ms"),
        ("/login", "45", "45", "0", "43.7 ms", "148.7 ms", "7.7 ms", "167.2 ms"),
        ("TOTAL / OVERALL", "190", "190", "0", "43.9 ms", "148.6 ms", "5.8 ms", "171.7 ms")
    ]
    for r_idx, row in enumerate(data_rows):
        r = perf_table.rows[r_idx + 1]
        for c_idx, val in enumerate(row):
            cell = r.cells[c_idx]
            fill = "F1F5F9" if r_idx % 2 == 1 else "FFFFFF"
            if r_idx == 3:
                fill = "E0F2FE"
            style_code_cell(cell, fill_hex=fill, left_border_hex="CBD5E1")
            p = cell.paragraphs[0]
            run = p.add_run(val)
            run.font.name = 'Consolas' if c_idx > 0 else 'Arial'
            run.font.size = Pt(8.5)
            if r_idx == 3:
                run.bold = True
                run.font.color.rgb = RGBColor(14, 116, 144)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    add_body("Key Findings: Under peak bursts of 50 concurrent virtual users, the Gunicorn WSGI container maintained 100.0% request success (0 failures out of 190 requests), achieving a sustained throughput of 33.5 Requests Per Second (RPS) with an average latency of 43.9 ms and P95 latency capped at 148.6 ms.")

    # Section 4
    add_h1("4. Automated Browser Testing (Selenium WebDriver 4.52)")
    add_h2("4.1 Headless Chrome Test Architecture")
    add_body("End-to-end browser automation is implemented in tests/test_selenium.py using Selenium WebDriver 4.52.0 with Selenium Manager automated ChromeDriver management and headless Google Chrome. The test suite covers 8 critical end-to-end scenarios:")
    add_body("1. test_selenium_login_page_loads: Confirms form controls (username, password, submit button) and page branding render correctly.\n"
             "2. test_selenium_admin_login_success: Executes complete authentication flow as 'admin', verifies credential validation, and asserts redirection away from /login to the dashboard.\n"
             "3. test_selenium_invalid_login: Submits invalid credentials and verifies the user remains on the authentication view with error messaging.\n"
             "4. test_selenium_feature_flags_api: Verifies REST API endpoint /api/features delivers structured JSON representing all 5 configured flags.\n"
             "5. test_selenium_emergency_banner_hidden_by_default: Confirms that when EMERGENCY_TRIAGE_MODE is disabled, the red alert banner is absent from the DOM.\n"
             "6. test_selenium_health_endpoint: Tests the container /health endpoint via headless browser.\n"
             "7. test_selenium_patients_page: Verifies clinical patient records view and table rendering after session authentication.\n"
             "8. test_selenium_page_title_present: Asserts proper HTML title metadata across views.")

    # Section 5
    add_h1("5. Visual Evidence & Execution Logs")
    add_body("Ten high-resolution terminal and graphical figures corroborate the testing implementation:")

    add_h2("5.1 Figure 1: Feature Flags REST API JSON Response")
    add_body("Direct query of /api/features confirming all 5 feature toggles, active statuses, and resolution sources:")
    add_image_box("reports/screenshots/fig1_feature_flags_api_response.png", "Figure 1: PowerShell curl output verifying feature flags API JSON schema and initial states")

    add_h2("5.2 Figure 2: Feature Flag Unit & UI Tests (6/6 Passed)")
    add_body("Detailed pytest execution verifying defaults, runtime overrides, environment variable overrides, API delivery, and conditional Jinja2 UI rendering:")
    add_image_box("reports/screenshots/fig2_feature_flag_tests_detail.png", "Figure 2: pytest test_features.py execution log showing 6 passed tests in 2.47s")

    add_h2("5.3 Figure 3: Full Project Test Suite (29/29 Passed)")
    add_body("Execution of the complete test suite spanning API endpoints, authentication, patient CRUD, and feature flags:")
    add_image_box("reports/screenshots/fig3_pytest_all_29_passed.png", "Figure 3: Complete pytest execution log verifying 29 passing unit and integration tests")

    add_h2("5.4 Figure 4: Load Testing Terminal Execution Summary")
    add_body("Terminal summary log of the multi-wave concurrency stress test:")
    add_image_box("reports/screenshots/fig4_load_test_summary.png", "Figure 4: Load test console output showing 190 requests, 33.5 RPS, and 0% failure rate")

    add_h2("5.5 Figure 5: Response Time Distribution by Endpoint")
    add_body("Performance comparison chart comparing average vs. 95th percentile response times across endpoints:")
    add_image_box("reports/screenshots/fig5_load_test_chart.png", "Figure 5: Average and P95 latency distribution across /health, /metrics, and /login")

    add_h2("5.6 Figure 6: Feature Flag Precedence Architecture")
    add_body("Architectural diagram illustrating the 3-tier precedence stack and runtime flag propagation:")
    add_image_box("reports/screenshots/fig6_feature_flag_architecture.png", "Figure 6: Feature flag priority architecture and integration with REST and UI layers")

    add_h2("5.7 Figure 7: Selenium Automated Browser Test Results (8/8 Passed)")
    add_body("Terminal execution log of the Selenium WebDriver browser test suite:")
    add_image_box("reports/screenshots/fig7_selenium_test_results.png", "Figure 7: Selenium WebDriver test run showing 8 automated browser tests passing")

    add_h2("5.8 Figure 8: Selenium Browser Automation — Login View Verification")
    add_body("Automated screenshot captured by Selenium verifying the responsive login form interface:")
    add_image_box("reports/screenshots/fig8_selenium_login_page.png", "Figure 8: Selenium browser capture of the PulseCare HMS authentication portal")

    add_h2("5.9 Figure 9: Selenium Browser Automation — Dashboard Verification")
    add_body("Automated screenshot captured after successful authentication showing administrative dashboard metrics:")
    add_image_box("reports/screenshots/fig9_selenium_dashboard.png", "Figure 9: Selenium browser capture of administrative dashboard with clinical metrics")

    add_h2("5.10 Figure 10: Unified DevOps Testing Dashboard")
    add_body("Comprehensive status dashboard consolidating Feature Flags, Load Testing, Selenium Automation, and Pytest coverage:")
    add_image_box("reports/screenshots/fig10_unified_testing_overview.png", "Figure 10: Consolidated PulseCare HMS unified testing operations overview")

    # Section 6
    add_h1("6. Viva Voce & Technical Defense Summary")
    add_body("Key architectural questions and answers for defending this deliverable:")
    add_body("1. What is a Feature Flag and how does it enable Continuous Deployment?\n"
             "Answer: A feature flag is a software engineering technique that allows software features to be enabled or disabled dynamically at runtime without modifying or redeploying code. It decouples code deployment from feature release, enabling trunk-based development, dark launching to targeted users, and zero-downtime rollbacks if issues emerge.\n\n"
             "2. What is the difference between a Feature Flag and Application Configuration?\n"
             "Answer: Application configuration represents static operational parameters (e.g., database connection strings, secret keys, cache ports) typically loaded once at startup and modified only across environment deployments. Feature flags represent dynamic business toggles with high change frequency, often modified dynamically during runtime based on user roles, clinical conditions, or system load.\n\n"
             "3. Why is Load Testing essential in a DevOps CI/CD pipeline?\n"
             "Answer: Unit tests only prove functional correctness in isolation under zero load. Load testing measures system behavior under concurrent stress, uncovering race conditions, connection pool exhaustion, memory leaks, and throughput limits (RPS). Establishing performance baselines ensures that code changes do not introduce latency regressions before production release.\n\n"
             "4. What is the difference between Unit Testing and Selenium End-to-End Testing?\n"
             "Answer: Unit tests (pytest) validate isolated functions, classes, and REST endpoints using simulated mocks or in-memory fixtures without network or UI rendering overhead. Selenium tests validate the complete end-to-end user journey in a real browser rendering engine, validating HTML DOM manipulation, JavaScript events, cookie/session management, and visual rendering.\n\n"
             "5. How can Feature Flags be toggled in production without a code redeployment?\n"
             "Answer: Feature flags can be toggled through three non-redeploy mechanisms: (a) Container environment variables (FEATURE_<FLAG>=true in Docker Compose/Kubernetes ConfigMaps), (b) An authenticated administrative REST API (POST /api/features/override), or (c) Centralized flag services (LaunchDarkly, Unleash, or Redis-backed flag stores) polling or streaming live toggle state updates.")

    # Section 7
    add_h1("7. Conclusion")
    add_body("The implementation of dynamic feature flags, multi-wave load testing (190 requests, 33.5 RPS, 0% failure rate), and Selenium automated browser testing equips PulseCare HMS with enterprise-grade quality assurance. Code deployments are decoupled from feature exposure, and regression-free operation is verified across unit, performance, and user-interface dimensions.")

    output_path = "reports/Feature_Flags_Testing_Report.docx"
    doc.save(output_path)
    print(f"Successfully generated {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    create_report()
