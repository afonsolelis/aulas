# /// script
# requires-python = ">=3.11"
# dependencies = ["prefect>=3.4,<4", "pandas>=2.2", "openpyxl>=3.1", "duckdb>=1.4,<3"]
# ///
"""An Excel workbook consumed by a Prefect flow, in one file.

The workbook is the Olist sample of Module 11 (eight sheets, every cell stored
as text). The flow reads two sheets at the same time, checks them before
anything is written, builds one mart per sheet with DuckDB and publishes the
marts as CSV files and as an artifact of the run in the Prefect UI. Each sheet
of the sample was drawn on its own (2,000 rows each), so the keys of one sheet
do not match the keys of another and the flow does not join them.

    uv run flow_excel.py                    # the workbook of the repository
    uv run flow_excel.py other_file.xlsx    # any workbook with the same sheets
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import pandas as pd
from prefect import flow, get_run_logger, task
from prefect.artifacts import create_markdown_artifact

HERE = Path(__file__).resolve().parent
WORKBOOK = HERE.parents[3] / "module-11-eng-software/assets/olist/olist-amostra.xlsx"
SHEETS = ["orders", "order_payments"]


@task(task_run_name="read-{sheet}", retries=2, retry_delay_seconds=3)
def read_sheet(path: Path, sheet: str) -> pd.DataFrame:
    """One sheet, one task run: a file locked by Excel or a slow network drive is worth a retry."""
    frame = pd.read_excel(path, sheet_name=sheet, dtype=str, engine="openpyxl")
    get_run_logger().info("%s: %d rows, %d columns", sheet, len(frame), frame.shape[1])
    return frame


@task
def check(orders: pd.DataFrame, payments: pd.DataFrame) -> None:
    """A wrong workbook stops the flow here, before any mart exists."""
    duplicated = int(orders["order_id"].duplicated().sum())
    not_money = int(pd.to_numeric(payments["payment_value"], errors="coerce").isna().sum())
    get_run_logger().info("duplicated orders: %d; payments without a value: %d", duplicated, not_money)
    if duplicated or not_money:
        raise ValueError(f"{duplicated} duplicated orders, {not_money} payments without a value")


@task
def delivery_by_month(orders: pd.DataFrame) -> pd.DataFrame:
    """The text of the cells becomes dates here; the query runs in DuckDB over the frame.

    Tasks run in threads, so each one opens its own connection instead of sharing the default one.
    """
    return duckdb.connect().sql(
        """
        SELECT strftime(order_purchase_timestamp::TIMESTAMP, '%Y-%m') AS month,
               count(*) AS delivered,
               round(avg(date_diff('day', order_purchase_timestamp::TIMESTAMP,
                                   order_delivered_customer_date::TIMESTAMP)), 1) AS days_to_deliver,
               round(100 * avg((order_delivered_customer_date::TIMESTAMP
                                > order_estimated_delivery_date::TIMESTAMP)::INT), 1) AS late_pct
        FROM orders
        WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
        GROUP BY ALL ORDER BY month
        """
    ).df()


@task
def payments_by_type(payments: pd.DataFrame) -> pd.DataFrame:
    return duckdb.connect().sql(
        """
        SELECT payment_type,
               count(*) AS payments,
               sum(payment_value::DECIMAL(12,2)) AS total,
               round(avg(payment_installments::INT), 1) AS installments
        FROM payments GROUP BY ALL ORDER BY total DESC
        """
    ).df()


def _markdown(frame: pd.DataFrame) -> str:
    header = "| " + " | ".join(frame.columns) + " |\n|" + "---|" * len(frame.columns) + "\n"
    return header + "\n".join("| " + " | ".join(map(str, row)) + " |" for row in frame.itertuples(index=False))


@task
def publish(marts: dict[str, pd.DataFrame], out_dir: Path) -> list[Path]:
    """The CSV files are for the next system; the artifact is for whoever opens the run in the UI."""
    out_dir.mkdir(parents=True, exist_ok=True)
    targets = []
    for name, frame in marts.items():
        targets.append(out_dir / f"{name}.csv")
        frame.to_csv(targets[-1], index=False)
    create_markdown_artifact(
        key="olist-marts", description="Marts built from the Olist workbook",
        markdown="\n\n".join(f"## {name}\n\n{_markdown(frame)}" for name, frame in marts.items()))
    return targets


@flow(name="excel-to-marts", log_prints=True)
def excel_to_marts(path: Path = WORKBOOK, out_dir: Path = HERE / "out") -> list[Path]:
    orders, payments = (read_sheet.submit(path, sheet) for sheet in SHEETS)  # two reads at the same time
    checked = check.submit(orders, payments)
    marts = {  # two marts at the same time, and only after the check
        "delivery_by_month": delivery_by_month.submit(orders, wait_for=[checked]),
        "payments_by_type": payments_by_type.submit(payments, wait_for=[checked]),
    }
    targets = publish(marts, out_dir)
    print("written:", ", ".join(target.name for target in targets))
    return targets


if __name__ == "__main__":
    excel_to_marts(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else WORKBOOK)
