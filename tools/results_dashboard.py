"""Render a self-contained results page from a pipeline verification JSON file."""

import argparse
import csv
import io
import json
from pathlib import Path
import re

LOCAL_PATH = re.compile(r"(?<![A-Za-z0-9])/(?:Users|private|tmp|home|var)/[^\s,\"\]]+")
LOCAL_PORT = re.compile(r"(https?://127\.0\.0\.1):\d+")


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Verification results</title>
  <style>
    :root {
      color-scheme: light;
      --ink: #172033;
      --muted: #647087;
      --line: #dce2eb;
      --surface: #ffffff;
      --canvas: #f3f6fa;
      --blue: #1859a9;
      --blue-dark: #124783;
      --green: #176844;
      --green-bg: #e6f5ed;
      --red: #9c2c34;
      --red-bg: #fdebed;
      --amber: #805300;
      --amber-bg: #fff3d4;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--canvas);
      color: var(--ink);
      font: 16px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    main { width: min(1120px, calc(100% - 32px)); margin: 40px auto 64px; }
    header {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 24px;
      margin-bottom: 24px;
    }
    h1 { margin: 0 0 6px; font-size: clamp(1.7rem, 3vw, 2.4rem); line-height: 1.15; }
    h2 { margin: 0 0 16px; font-size: 1.15rem; }
    p { margin: 0; }
    .subtitle, .meta { color: var(--muted); }
    .actions { display: flex; flex-wrap: wrap; gap: 10px; }
    button {
      min-height: 42px;
      border: 1px solid var(--blue);
      border-radius: 8px;
      padding: 9px 14px;
      background: var(--blue);
      color: white;
      font: inherit;
      font-weight: 650;
      cursor: pointer;
    }
    button.secondary { background: white; color: var(--blue-dark); }
    button:hover { background: var(--blue-dark); border-color: var(--blue-dark); }
    button.secondary:hover { color: white; }
    button:focus-visible { outline: 3px solid #8bb9f0; outline-offset: 3px; }
    .card {
      border: 1px solid var(--line);
      border-radius: 12px;
      background: var(--surface);
      box-shadow: 0 2px 8px #1720330a;
      padding: 20px;
      margin-bottom: 18px;
    }
    .status-line { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
    .badge {
      display: inline-flex;
      align-items: center;
      border-radius: 999px;
      padding: 4px 11px;
      font-size: .82rem;
      font-weight: 750;
      letter-spacing: .035em;
      text-transform: uppercase;
    }
    .badge.pass { color: var(--green); background: var(--green-bg); }
    .badge.fail { color: var(--red); background: var(--red-bg); }
    .badge.pending { color: var(--amber); background: var(--amber-bg); }
    .metrics { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
    .metric { padding: 15px; border: 1px solid var(--line); border-radius: 9px; }
    .metric strong { display: block; font-size: 1.45rem; line-height: 1.2; }
    .metric span { display: block; margin-top: 5px; color: var(--muted); font-size: .92rem; }
    .meta { margin-top: 16px; font-size: .88rem; overflow-wrap: anywhere; }
    .meta div + div { margin-top: 4px; }
    .failure { margin-top: 16px; padding: 12px 14px; border-left: 4px solid var(--red); border-radius: 6px; background: var(--red-bg); color: var(--red); }
    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; text-align: left; }
    th, td { padding: 11px 12px; border-bottom: 1px solid var(--line); vertical-align: top; }
    th { color: var(--muted); font-size: .82rem; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; }
    td.reason { min-width: 290px; }
    .footer { margin-top: 18px; color: var(--muted); font-size: .86rem; }
    @media (max-width: 720px) {
      main { margin-top: 24px; }
      header { display: block; }
      .actions { margin-top: 18px; }
      .metrics { grid-template-columns: 1fr; }
      .card { padding: 16px; }
    }
  </style>
</head>
<body>
  <main>
    <header>
      <div>
        <h1 id="title">Verification results</h1>
        <p class="subtitle">Baseline, API contract, and mutation outcomes</p>
      </div>
      <div class="actions" aria-label="Download results">
        <button id="download-json" type="button">Download full results (JSON)</button>
        <button id="download-csv" class="secondary" type="button">Download summary (CSV)</button>
      </div>
    </header>
    <section class="card" aria-labelledby="summary-heading">
      <div class="status-line">
        <h2 id="summary-heading">Overall result</h2>
        <span id="overall" class="badge pending" role="status">Loading</span>
      </div>
      <div class="metrics">
        <div class="metric"><strong id="baseline-value">—</strong><span>Baselines passed</span></div>
        <div class="metric"><strong id="api-value">—</strong><span>Unauthenticated API check</span></div>
        <div class="metric"><strong id="mutant-value">—</strong><span>Targeted mutants killed</span></div>
      </div>
      <div id="metadata" class="meta"></div>
      <div id="failure" class="failure" hidden></div>
    </section>
    <section class="card" aria-labelledby="baseline-heading">
      <h2 id="baseline-heading">Baseline runs</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Run</th><th>Result</th><th>Scenarios passed</th></tr></thead>
          <tbody id="baseline-rows"></tbody>
        </table>
      </div>
    </section>
    <section class="card" aria-labelledby="mutant-heading">
      <h2 id="mutant-heading">Mutation results</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Fault</th><th>Target</th><th>Branch hits</th><th>Outcome</th><th>Failure reason</th></tr></thead>
          <tbody id="mutant-rows"></tbody>
        </table>
      </div>
    </section>
    <p class="footer">The downloads are generated locally. Local filesystem paths and ephemeral localhost ports are redacted; no data is sent to a service.</p>
  </main>
  <script id="verification-data" type="application/json">__REPORT_JSON__</script>
  <script>
    "use strict";
    const report = JSON.parse(document.getElementById("verification-data").textContent);
    const baselines = Array.isArray(report.baselines) ? report.baselines : [];
    const mutants = Array.isArray(report.mutants) ? report.mutants : [];
    const passedBaselines = baselines.filter((run) => run.passed === true).length;
    const killedMutants = mutants.filter((mutant) => mutant.outcome === "killed").length;
    const apiStatus = report.api && report.api.status ? report.api.status : "not recorded";
    const requirement = safeName(report.requirement || "test-run");

    document.title = `${report.requirement || "Test run"} results`;
    setText("title", `${report.requirement || "Test run"} results`);
    const overall = document.getElementById("overall");
    overall.textContent = report.passed === true ? "Passed" : "Needs review";
    overall.className = `badge ${report.passed === true ? "pass" : "fail"}`;
    setText("baseline-value", `${passedBaselines} / ${baselines.length}`);
    setText("api-value", apiStatus);
    setText("mutant-value", `${killedMutants} / ${mutants.length}`);
    addMetadata("Git commit", report.git_sha || "not recorded");
    addMetadata("Approved feature SHA-256", report.feature_sha256 || "not recorded");
    if (report.failure) {
      const failure = document.getElementById("failure");
      failure.textContent = report.failure;
      failure.hidden = false;
    }

    for (const run of baselines) {
      const row = document.createElement("tr");
      addCell(row, run.name || "Baseline");
      addCell(row, run.passed === true ? "Passed" : "Failed");
      const cases = run.cases && typeof run.cases === "object" ? Object.values(run.cases) : [];
      const passedCases = cases.filter((test) => test.status === "passed").length;
      addCell(row, cases.length ? `${passedCases} / ${cases.length}` : "—");
      document.getElementById("baseline-rows").appendChild(row);
    }

    for (const mutant of mutants) {
      const row = document.createElement("tr");
      addCell(row, mutant.fault || "Unknown fault");
      addCell(row, mutant.ac || "—");
      addCell(row, mutant.fault_hits ?? "—");
      addCell(row, mutant.outcome || "unknown");
      const reason = document.createElement("td");
      reason.className = "reason";
      reason.textContent = mutant.reason || "—";
      row.appendChild(reason);
      document.getElementById("mutant-rows").appendChild(row);
    }

    document.getElementById("download-json").addEventListener("click", () => {
      download(`${requirement}-results.json`, JSON.stringify(report, null, 2), "application/json");
    });
    document.getElementById("download-csv").addEventListener("click", () => {
      download(`${requirement}-summary.csv`, summaryCsv(), "text/csv;charset=utf-8");
    });

    function setText(id, value) {
      document.getElementById(id).textContent = String(value);
    }
    function addMetadata(label, value) {
      const row = document.createElement("div");
      const strong = document.createElement("strong");
      strong.textContent = `${label}: `;
      row.append(strong, document.createTextNode(String(value)));
      document.getElementById("metadata").appendChild(row);
    }
    function addCell(row, value) {
      const cell = document.createElement("td");
      cell.textContent = String(value);
      row.appendChild(cell);
    }
    function summaryCsv() {
      const rows = [["type", "name", "status", "acceptance_criterion", "fault_hits", "reason"]];
      for (const run of baselines) {
        rows.push(["baseline", run.name || "", run.passed === true ? "passed" : "failed", "", "", ""]);
      }
      rows.push(["api", "Unauthenticated current-user request", apiStatus, "", "", ""]);
      for (const mutant of mutants) {
        rows.push(["mutant", mutant.fault || "", mutant.outcome || "unknown", mutant.ac || "", mutant.fault_hits ?? "", mutant.reason || ""]);
      }
      return rows.map((row) => row.map(csvCell).join(",")).join("\r\n") + "\r\n";
    }
    function csvCell(value) {
      return `"${String(value).replaceAll('"', '""')}"`;
    }
    function download(filename, contents, type) {
      const link = document.createElement("a");
      const url = URL.createObjectURL(new Blob([contents], { type }));
      link.href = url;
      link.download = filename;
      link.style.display = "none";
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
    function safeName(value) {
      return String(value).toLowerCase().replace(/[^a-z0-9-]+/g, "-").replace(/^-|-$/g, "") || "test-run";
    }
  </script>
</body>
</html>
"""


def dashboard_html(report):
    payload = json.dumps(report, ensure_ascii=False, separators=(",", ":"))
    payload = (
        payload.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    return TEMPLATE.replace("__REPORT_JSON__", payload)


def sanitize_report(value):
    """Redact workstation paths and ephemeral local ports from shareable output."""
    if isinstance(value, dict):
        return {key: sanitize_report(item) for key, item in value.items()}
    if isinstance(value, list):
        return [sanitize_report(item) for item in value]
    if isinstance(value, str):
        value = LOCAL_PATH.sub("<local-path>", value)
        return LOCAL_PORT.sub(r"\1:<port>", value)
    return value


def summary_csv(report):
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("type", "name", "status", "acceptance_criterion", "fault_hits", "reason"))
    for run in report.get("baselines", []):
        writer.writerow(("baseline", run.get("name", ""), "passed" if run.get("passed") else "failed", "", "", ""))
    api = report.get("api", {})
    writer.writerow(("api", "Unauthenticated current-user request", api.get("status", "not recorded"), "", "", ""))
    for mutant in report.get("mutants", []):
        writer.writerow((
            "mutant", mutant.get("fault", ""), mutant.get("outcome", "unknown"),
            mutant.get("ac", ""), mutant.get("fault_hits", ""), mutant.get("reason", ""),
        ))
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="pipeline verification JSON file")
    parser.add_argument("--output", type=Path, help="HTML output path (default: alongside the report)")
    parser.add_argument("--output-json", type=Path, help="write a sanitized JSON copy")
    parser.add_argument("--csv-output", type=Path, help="write a CSV summary")
    args = parser.parse_args()
    try:
        report = json.loads(args.report.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        parser.error(f"cannot read verification JSON: {error}")
    if not isinstance(report, dict) or not isinstance(report.get("baselines"), list) or not isinstance(report.get("mutants"), list):
        parser.error("report must contain baseline and mutant result arrays")
    report = sanitize_report(report)
    output = args.output or args.report.with_name("results.html")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(dashboard_html(report), encoding="utf-8")
    print(f"Results dashboard written to {output}")
    if args.output_json:
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Sanitized JSON report written to {args.output_json}")
    if args.csv_output:
        args.csv_output.parent.mkdir(parents=True, exist_ok=True)
        args.csv_output.write_text(summary_csv(report), encoding="utf-8")
        print(f"CSV summary written to {args.csv_output}")


if __name__ == "__main__":
    main()
