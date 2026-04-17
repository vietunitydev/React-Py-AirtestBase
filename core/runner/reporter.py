"""Reporter: receives results list → generates HTML report.
No dependency on threading or scheduler.
"""
import logging
import os
from html import escape

from core.configs.settings import REPORT_DIR

logger = logging.getLogger(__name__)


def _build_final_rows(results: list) -> list[str]:
    """HTML rows cho bảng 'Final Status Per Test' (lần thử cuối của mỗi test)."""
    final_by_test: dict = {}
    for item in results:
        key = item["test_file"]
        previous = final_by_test.get(key)
        if not previous or item["attempt"] >= previous["attempt"]:
            final_by_test[key] = item

    rows = []
    for test_file in sorted(final_by_test.keys()):
        item = final_by_test[test_file]
        rows.append(
            "<tr>"
            f"<td>{escape(item['test_name'])}</td>"
            f"<td>{escape(item['device_id'])}</td>"
            f"<td>{item['attempt']}</td>"
            f"<td>{escape(item['status'])}</td>"
            f"<td>{escape(item['error'] or '')}</td>"
            "</tr>"
        )
    return rows


def _build_detail_rows(results: list, run_report_dir: str) -> list[str]:
    """HTML rows cho bảng 'All Attempts' (toàn bộ lịch sử chạy)."""
    rows = []
    for item in results:
        rel_report = os.path.relpath(item["report_file"], start=run_report_dir)
        report_link = (
            f'<a href="{escape(rel_report)}">Open report</a>'
            if os.path.exists(item["report_file"])
            else "N/A"
        )
        rows.append(
            "<tr>"
            f"<td>{escape(item['device_id'])}</td>"
            f"<td>{escape(item['test_name'])}</td>"
            f"<td>{item['attempt']}</td>"
            f"<td>{escape(item['status'])}</td>"
            f"<td>{item['return_code'] if item['return_code'] is not None else 'N/A'}</td>"
            f"<td>{item['duration_seconds']}</td>"
            f"<td>{escape(item['error'] or '')}</td>"
            f"<td>{report_link}</td>"
            "</tr>"
        )
    return rows


def build_summary_report(results: list, date_str: str, run_id: str) -> str:
    """Tạo summary.html tổng hợp toàn bộ kết quả của một run.

    Returns:
        Đường dẫn tuyệt đối đến file summary.html đã tạo.
    """
    run_report_dir = os.path.join(REPORT_DIR, date_str, run_id)
    os.makedirs(run_report_dir, exist_ok=True)
    summary_file = os.path.join(run_report_dir, "summary.html")

    final_rows = _build_final_rows(results)
    detail_rows = _build_detail_rows(results, run_report_dir)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Airtest Summary - {escape(run_id)}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 24px; }}
    h1, h2 {{ margin-bottom: 8px; }}
    table {{ border-collapse: collapse; width: 100%; margin-bottom: 24px; }}
    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
    th {{ background: #f5f5f5; }}
    tr:nth-child(even) {{ background: #fafafa; }}
  </style>
</head>
<body>
  <h1>Run Summary</h1>
  <p>Date: {escape(date_str)} | Run ID: {escape(run_id)}</p>
  <h2>Final Status Per Test</h2>
  <table>
    <thead>
      <tr>
        <th>Test</th>
        <th>Device</th>
        <th>Attempt</th>
        <th>Status</th>
        <th>Error</th>
      </tr>
    </thead>
    <tbody>
      {''.join(final_rows)}
    </tbody>
  </table>
  <h2>All Attempts</h2>
  <table>
    <thead>
      <tr>
        <th>Device</th>
        <th>Test</th>
        <th>Attempt</th>
        <th>Status</th>
        <th>Return Code</th>
        <th>Duration (s)</th>
        <th>Error</th>
        <th>Report</th>
      </tr>
    </thead>
    <tbody>
      {''.join(detail_rows)}
    </tbody>
  </table>
</body>
</html>
"""

    with open(summary_file, "w", encoding="utf-8") as f:
        f.write(html)

    logger.info("Summary report written: %s", summary_file)
    return summary_file
