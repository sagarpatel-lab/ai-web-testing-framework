"""Multi-format report generator — HTML, JSON, PDF, JUnit XML."""

import json
import logging
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from jinja2 import Template

from config.settings import Settings
from core.test_runner import SuiteResult, TestResult
from utils.helpers import sanitize_filename, format_duration

logger = logging.getLogger(__name__)

_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Test Report — {{ suite.suite_name }}</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
           background: #f0f2f5; color: #1a1a2e; }
    .header { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
              color: white; padding: 40px; }
    .header h1 { font-size: 28px; font-weight: 700; margin-bottom: 8px; }
    .header p { opacity: 0.7; font-size: 14px; }
    .summary { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
               gap: 16px; padding: 32px; }
    .card { background: white; border-radius: 12px; padding: 24px; text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
    .card .value { font-size: 36px; font-weight: 800; margin-bottom: 4px; }
    .card .label { font-size: 12px; color: #666; text-transform: uppercase; letter-spacing: 1px; }
    .pass { color: #10b981; } .fail { color: #ef4444; }
    .warn { color: #f59e0b; } .info { color: #3b82f6; }
    .section { padding: 0 32px 32px; }
    .section h2 { font-size: 18px; margin-bottom: 16px; color: #1a1a2e; }
    table { width: 100%; border-collapse: collapse; background: white;
            border-radius: 12px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
    th { background: #f8fafc; padding: 14px 16px; text-align: left;
         font-size: 11px; text-transform: uppercase; letter-spacing: 1px; color: #64748b; }
    td { padding: 14px 16px; border-top: 1px solid #f1f5f9; font-size: 14px; }
    tr:hover td { background: #f8fafc; }
    .badge { display: inline-block; padding: 4px 10px; border-radius: 20px;
             font-size: 11px; font-weight: 700; letter-spacing: 0.5px; }
    .badge-pass { background: #d1fae5; color: #065f46; }
    .badge-fail { background: #fee2e2; color: #991b1b; }
    .error-msg { color: #ef4444; font-size: 12px; font-family: monospace; }
    .screenshot-link { color: #3b82f6; font-size: 12px; text-decoration: none; }
    .bug-section { margin-top: 40px; }
    .bug-card { background: white; border-radius: 12px; padding: 24px; margin-bottom: 16px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08); border-left: 4px solid #ef4444; }
    .bug-card.high { border-color: #f59e0b; }
    .bug-card.medium { border-color: #3b82f6; }
    .bug-card.low { border-color: #10b981; }
    .bug-title { font-weight: 700; font-size: 16px; margin-bottom: 8px; }
    .bug-meta { font-size: 12px; color: #666; margin-bottom: 12px; }
    .bug-section-title { font-weight: 600; margin: 12px 0 4px; font-size: 13px; color: #374151; }
    ul { padding-left: 20px; }
    li { margin-bottom: 4px; font-size: 13px; }
    .footer { text-align: center; padding: 24px; color: #999; font-size: 12px; }
  </style>
</head>
<body>
  <div class="header">
    <h1>Test Report — {{ suite.suite_name }}</h1>
    <p>Run ID: {{ suite.run_id }} &nbsp;|&nbsp; {{ suite.started_at }} &nbsp;|&nbsp;
       Duration: {{ duration }}</p>
  </div>

  <div class="summary">
    <div class="card"><div class="value info">{{ suite.total }}</div><div class="label">Total Tests</div></div>
    <div class="card"><div class="value pass">{{ suite.passed }}</div><div class="label">Passed</div></div>
    <div class="card"><div class="value fail">{{ suite.failed }}</div><div class="label">Failed</div></div>
    <div class="card"><div class="value {% if suite.pass_rate >= 90 %}pass{% elif suite.pass_rate >= 70 %}warn{% else %}fail{% endif %}">
      {{ "%.1f"|format(suite.pass_rate) }}%</div><div class="label">Pass Rate</div></div>
  </div>

  <div class="section">
    <h2>Test Results</h2>
    <table>
      <thead>
        <tr><th>#</th><th>Test Name</th><th>Status</th><th>Duration</th><th>URL</th><th>Error / Details</th></tr>
      </thead>
      <tbody>
      {% for r in suite.results %}
        <tr>
          <td>{{ loop.index }}</td>
          <td>{{ r.test_name }}</td>
          <td><span class="badge badge-{{ 'pass' if r.passed else 'fail' }}">{{ r.status }}</span></td>
          <td>{{ "%.0f"|format(r.duration_ms) }}ms</td>
          <td style="font-size:12px;max-width:200px;overflow:hidden;text-overflow:ellipsis">{{ r.page_url }}</td>
          <td>
            {% if r.error %}<span class="error-msg">{{ r.error[:120] }}</span>{% endif %}
            {% if r.screenshot_path %}
              <a class="screenshot-link" href="{{ r.screenshot_path }}" target="_blank">View screenshot</a>
            {% endif %}
            {% if r.healed_locators > 0 %}
              <span style="color:#f59e0b;font-size:12px"> ⚡ {{ r.healed_locators }} healed</span>
            {% endif %}
          </td>
        </tr>
      {% endfor %}
      </tbody>
    </table>
  </div>

  {% if bug_reports %}
  <div class="section bug-section">
    <h2>Bug Reports ({{ bug_reports|length }})</h2>
    {% for bug in bug_reports %}
    <div class="bug-card {{ bug.severity }}">
      <div class="bug-title">{{ bug.title }}</div>
      <div class="bug-meta">
        ID: {{ bug.id }} &nbsp;|&nbsp; Severity: <strong>{{ bug.severity.upper() }}</strong>
        &nbsp;|&nbsp; Category: {{ bug.category }} &nbsp;|&nbsp; {{ bug.created_at }}
      </div>
      <div class="bug-section-title">Description</div>
      <p style="font-size:13px">{{ bug.description }}</p>
      <div class="bug-section-title">Root Cause</div>
      <p style="font-size:13px">{{ bug.root_cause }}</p>
      <div class="bug-section-title">Fix Suggestions</div>
      <ul>{% for fix in bug.fix_suggestions %}<li>{{ fix }}</li>{% endfor %}</ul>
      {% if bug.screenshot_path %}
      <div style="margin-top:12px">
        <a class="screenshot-link" href="{{ bug.screenshot_path }}" target="_blank">View Failure Screenshot</a>
      </div>
      {% endif %}
    </div>
    {% endfor %}
  </div>
  {% endif %}

  <div class="footer">
    Generated by AI Web Testing Framework &nbsp;|&nbsp; {{ generated_at }}
  </div>
</body>
</html>"""


class ReportGenerator:
    """Generates test reports in HTML, JSON, PDF, and JUnit XML formats.

    Args:
        settings: Framework settings.
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.report_dir = Path(settings.report_dir)
        self.report_dir.mkdir(parents=True, exist_ok=True)

    async def generate_all(self, suite_result: SuiteResult) -> List[str]:
        """Generate all configured report formats.

        Args:
            suite_result: Completed suite execution results.

        Returns:
            List of paths to generated report files.
        """
        paths = []
        for fmt in self.settings.report_formats_list:
            try:
                if fmt == "html":
                    paths.append(await self.generate_html(suite_result))
                elif fmt == "json":
                    paths.append(await self.generate_json(suite_result))
                elif fmt == "pdf":
                    pdf_path = await self.generate_pdf(suite_result)
                    if pdf_path:
                        paths.append(pdf_path)
                elif fmt in ("junit", "xml"):
                    paths.append(await self.generate_junit(suite_result))
            except Exception as exc:
                logger.error(f"Failed to generate {fmt} report: {exc}")
        return paths

    async def generate_html(self, suite_result: SuiteResult) -> str:
        """Generate an interactive HTML report."""
        path = self._path(suite_result, "html")
        template = Template(_HTML_TEMPLATE)
        html = template.render(
            suite=suite_result,
            bug_reports=suite_result.bug_reports,
            duration=format_duration(suite_result.duration_ms),
            generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )
        path.write_text(html, encoding="utf-8")
        logger.info(f"HTML report: {path}")
        return str(path)

    async def generate_json(self, suite_result: SuiteResult) -> str:
        """Generate a structured JSON report."""
        path = self._path(suite_result, "json")
        data = {
            **suite_result.to_dict(),
            "bug_reports": [b.to_dict() for b in suite_result.bug_reports],
            "generated_at": datetime.now().isoformat(),
        }
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info(f"JSON report: {path}")
        return str(path)

    async def generate_junit(self, suite_result: SuiteResult) -> str:
        """Generate JUnit XML report (compatible with Jenkins, GitHub Actions, GitLab)."""
        path = self._path(suite_result, "xml", prefix="junit")

        root = ET.Element("testsuites")
        suite_el = ET.SubElement(root, "testsuite",
            name=suite_result.suite_name,
            tests=str(suite_result.total),
            failures=str(suite_result.failed),
            errors="0",
            skipped=str(suite_result.skipped),
            time=str(round(suite_result.duration_ms / 1000, 3)),
            timestamp=suite_result.started_at,
        )

        for result in suite_result.results:
            tc = ET.SubElement(suite_el, "testcase",
                name=result.test_name,
                classname=result.suite_name,
                time=str(round(result.duration_ms / 1000, 3)),
            )
            if not result.passed:
                failure = ET.SubElement(tc, "failure", message=result.error[:200])
                if result.screenshot_path:
                    failure.text = f"Screenshot: {result.screenshot_path}\n{result.error}"

        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ")
        tree.write(str(path), encoding="unicode", xml_declaration=True)
        logger.info(f"JUnit XML report: {path}")
        return str(path)

    async def generate_pdf(self, suite_result: SuiteResult) -> Optional[str]:
        """Generate a PDF report using HTML2PDF conversion (multiple fallbacks)."""
        try:
            import weasyprint
            html_path = await self.generate_html(suite_result)
            pdf_path = self._path(suite_result, "pdf")
            weasyprint.HTML(filename=html_path).write_pdf(str(pdf_path))
            logger.info(f"PDF report (weasyprint): {pdf_path}")
            return str(pdf_path)
        except ImportError:
            logger.debug("weasyprint not installed — trying pdfkit")
            return await self._generate_pdf_pdfkit(suite_result)
        except Exception as exc:
            logger.debug(f"WeasyPrint PDF generation failed: {exc} — trying pdfkit")
            return await self._generate_pdf_pdfkit(suite_result)

    async def _generate_pdf_pdfkit(self, suite_result: SuiteResult) -> Optional[str]:
        """Generate PDF using pdfkit (requires wkhtmltopdf)."""
        try:
            import pdfkit
            html_path = await self.generate_html(suite_result)
            pdf_path = self._path(suite_result, "pdf")
            pdfkit.from_file(html_path, str(pdf_path), options={"quiet": ""})
            logger.info(f"PDF report (pdfkit): {pdf_path}")
            return str(pdf_path)
        except ImportError:
            logger.debug("pdfkit not installed — trying reportlab")
            return await self._generate_pdf_reportlab(suite_result)
        except Exception as exc:
            logger.debug(f"pdfkit PDF generation failed: {exc} — trying reportlab")
            return await self._generate_pdf_reportlab(suite_result)

    async def _generate_pdf_reportlab(self, suite_result: SuiteResult) -> Optional[str]:
        """Generate PDF using reportlab as last resort."""
        try:
            from utils.pdf_converter import html_to_pdf_reportlab
            html_path = await self.generate_html(suite_result)
            pdf_path = self._path(suite_result, "pdf")
            success = await html_to_pdf_reportlab(html_path, str(pdf_path))
            if success:
                logger.info(f"PDF report (reportlab): {pdf_path}")
                return str(pdf_path)
            else:
                logger.warning("reportlab PDF generation skipped")
                return None
        except Exception as exc:
            logger.warning(f"All PDF generators failed: {exc} — HTML and JSON reports available")
            return None

    def _path(self, result: SuiteResult, extension: str, prefix: str = "report") -> Path:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = sanitize_filename(result.suite_name)[:30]
        filename = f"{prefix}_{safe_name}_{result.run_id[:8]}_{ts}.{extension}"
        return self.report_dir / filename
