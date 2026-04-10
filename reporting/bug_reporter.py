"""Bug reporter — consolidates and exports bug reports."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from config.settings import Settings
from ai.bug_analyzer import BugReport
from utils.helpers import sanitize_filename

logger = logging.getLogger(__name__)


class BugReporter:
    """Consolidates bug reports from a test run into exportable formats.

    Produces:
    - JSON bug report file (machine-readable)
    - Markdown bug report file (human-readable, paste into Jira/GitHub)
    - Summary statistics

    Args:
        settings: Framework settings.
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.report_dir = Path(settings.report_dir)
        self.report_dir.mkdir(parents=True, exist_ok=True)

    async def export_all(
        self, bug_reports: List[BugReport], run_id: str, suite_name: str
    ) -> List[str]:
        """Export bug reports in all formats.

        Args:
            bug_reports: List of bug reports from a test run.
            run_id: Test run ID.
            suite_name: Suite name for the filename.

        Returns:
            List of paths to exported files.
        """
        if not bug_reports:
            return []

        paths = []
        try:
            paths.append(await self.export_json(bug_reports, run_id, suite_name))
            paths.append(await self.export_markdown(bug_reports, run_id, suite_name))
        except Exception as exc:
            logger.error(f"Bug report export failed: {exc}")
        return paths

    async def export_json(
        self, bug_reports: List[BugReport], run_id: str, suite_name: str
    ) -> str:
        """Export bug reports as JSON.

        Args:
            bug_reports: Bug reports to export.
            run_id: Test run ID.
            suite_name: Suite name.

        Returns:
            Path to the JSON file.
        """
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = sanitize_filename(suite_name)[:30]
        path = self.report_dir / f"bugs_{safe_name}_{run_id[:8]}_{ts}.json"

        data = {
            "run_id": run_id,
            "suite_name": suite_name,
            "generated_at": datetime.now().isoformat(),
            "total_bugs": len(bug_reports),
            "by_severity": self._count_by_severity(bug_reports),
            "bugs": [b.to_dict() for b in bug_reports],
        }
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info(f"Bug JSON report: {path}")
        return str(path)

    async def export_markdown(
        self, bug_reports: List[BugReport], run_id: str, suite_name: str
    ) -> str:
        """Export bug reports as a Markdown document.

        Args:
            bug_reports: Bug reports to export.
            run_id: Test run ID.
            suite_name: Suite name.

        Returns:
            Path to the Markdown file.
        """
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = sanitize_filename(suite_name)[:30]
        path = self.report_dir / f"bugs_{safe_name}_{run_id[:8]}_{ts}.md"

        lines = [
            f"# Bug Report — {suite_name}",
            "",
            f"- **Run ID:** `{run_id}`",
            f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"- **Total Bugs:** {len(bug_reports)}",
            "",
            "## Summary by Severity",
            "",
        ]
        severity_counts = self._count_by_severity(bug_reports)
        for sev, count in severity_counts.items():
            emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(sev, "⚪")
            lines.append(f"| {emoji} {sev.capitalize()} | {count} |")

        lines += ["", "---", "", "## Bug Details", ""]

        for i, bug in enumerate(
            sorted(bug_reports, key=lambda b: ["critical","high","medium","low"].index(b.severity) if b.severity in ["critical","high","medium","low"] else 99),
            start=1
        ):
            severity_emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(bug.severity, "⚪")
            lines += [
                f"### {i}. {severity_emoji} {bug.title}",
                "",
                f"| Field | Value |",
                f"|---|---|",
                f"| **ID** | `{bug.id}` |",
                f"| **Severity** | {bug.severity.upper()} |",
                f"| **Category** | {bug.category} |",
                f"| **Test** | {bug.test_name} |",
                f"| **URL** | {bug.page_url} |",
                f"| **Detected** | {bug.created_at} |",
                "",
                "**Description**",
                "",
                bug.description,
                "",
                "**Root Cause**",
                "",
                bug.root_cause,
                "",
                "**Expected vs Actual**",
                "",
                f"- Expected: {bug.expected_behaviour}",
                f"- Actual: {bug.actual_behaviour}",
                "",
                "**Steps to Reproduce**",
                "",
            ]
            for j, step in enumerate(bug.steps_to_reproduce, 1):
                lines.append(f"{j}. {step}")

            lines += ["", "**Fix Suggestions**", ""]
            for fix in bug.fix_suggestions:
                lines.append(f"- {fix}")

            if bug.screenshot_path:
                lines += ["", f"**Screenshot:** `{bug.screenshot_path}`"]
            lines += ["", "---", ""]

        path.write_text("\n".join(lines), encoding="utf-8")
        logger.info(f"Bug Markdown report: {path}")
        return str(path)

    def get_summary(self, bug_reports: List[BugReport]) -> dict:
        """Get a summary dict of bug reports by severity.

        Args:
            bug_reports: List of bug reports.

        Returns:
            Summary dict with counts and totals.
        """
        return {
            "total": len(bug_reports),
            "by_severity": self._count_by_severity(bug_reports),
            "by_category": self._count_by_field(bug_reports, "category"),
        }

    @staticmethod
    def _count_by_severity(bugs: List[BugReport]) -> dict:
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for bug in bugs:
            counts[bug.severity] = counts.get(bug.severity, 0) + 1
        return counts

    @staticmethod
    def _count_by_field(bugs: List[BugReport], field: str) -> dict:
        counts: dict = {}
        for bug in bugs:
            val = getattr(bug, field, "other")
            counts[val] = counts.get(val, 0) + 1
        return counts
