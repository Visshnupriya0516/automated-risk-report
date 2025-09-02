# src/report_generator.py
from __future__ import annotations
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors

from .utils import log, load_config, ensure_dir


def generate_report(metrics: dict | None, processed: dict | None = None) -> dict:
    """Generate CSV + PNG summaries of metrics if available."""
    cfg = load_config(None)
    reports_dir = Path(cfg["paths"]["reports"])
    ensure_dir(reports_dir)

    summary: dict[str, str] = {}

    if not metrics:
        log.warning("⚠️ No metrics available — skipping summary CSV/PNG generation.")
        return summary

    # --- CSV summaries ---
    for key, df in metrics.items():
        try:
            if df is not None and not df.empty:
                last = df.iloc[-1].sort_values(ascending=False)
                out = reports_dir / f"{key}_summary.csv"
                pd.DataFrame(last).to_csv(out)
                log.info("Wrote summary %s", out)
                summary[key] = str(out)
        except Exception as e:
            log.warning("Skipping %s summary: %s", key, e)

    # --- Volatility chart ---
    try:
        if "volatility" in metrics and not metrics["volatility"].empty:
            vol = metrics["volatility"].iloc[-1].dropna().nlargest(20)
            plt.figure(figsize=(10, 6))
            vol.sort_values().plot(kind="barh")
            plt.title("Top 20 Volatility (latest)")
            out = reports_dir / "report_vol_top20.png"
            plt.tight_layout()
            plt.savefig(out)
            plt.close()
            summary["vol_chart"] = str(out)
            log.info("Saved report chart %s", out)
    except Exception as e:
        log.exception("Could not write volatility chart: %s", e)

    log.info("✅ Report generation complete. Outputs: %s", summary)
    return summary


def generate_excel_report(metrics: dict | None, processed: dict | None = None, path: str | None = None) -> str:
    """Generate Excel report with all available metrics and optionally processed returns."""
    cfg = load_config(None)
    reports_dir = Path(cfg["paths"]["reports"])
    ensure_dir(reports_dir)

    if path is None:
        path = reports_dir / "risk_report.xlsx"

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        # Save all metrics
        if metrics:
            for key, df in metrics.items():
                if df is not None and not df.empty:
                    df.to_excel(writer, sheet_name=key[:30])
        else:
            log.warning("No metrics to include in Excel report.")

        # Save processed returns if provided
        if processed and isinstance(processed, dict) and "returns" in processed:
            processed["returns"].to_excel(writer, sheet_name="returns")

    log.info("📊 Excel report written to %s", path)
    return str(path)


def generate_pdf_report(metrics: dict | None, processed: dict | None = None, prepared_by: str = "AutoRisk", path: str | None = None) -> str:
    """Generate simple PDF report with first available metric summary."""
    cfg = load_config(None)
    reports_dir = Path(cfg["paths"]["reports"])
    ensure_dir(reports_dir)

    if path is None:
        path = reports_dir / "risk_report.pdf"

    c = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4

    # Title
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width / 2, height - 50, "Risk Report")
    c.setFont("Helvetica", 12)
    c.drawCentredString(width / 2, height - 70, f"Prepared by {prepared_by}")
    c.line(50, height - 80, width - 50, height - 80)
    c.showPage()

    # Summary table from first available metric
    if metrics:
        try:
            first_key, df = next(((k, v) for k, v in metrics.items() if v is not None and not v.empty), (None, None))
            if first_key and df is not None:
                summary = df.iloc[-1].dropna().sort_values(ascending=False).reset_index()
                summary.columns = ["Ticker", "Value"]

                data = [summary.columns.tolist()] + summary.values.tolist()
                table = Table(data)
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.black),
                ]))
                table.wrapOn(c, width - 100, height - 100)
                table.drawOn(c, 50, height - 300)
        except Exception as e:
            log.warning("Skipping PDF summary table: %s", e)
    else:
        log.warning("No metrics available — PDF report will only contain title page.")

    c.save()
    log.info("📄 PDF report written to %s", path)
    return str(path)
