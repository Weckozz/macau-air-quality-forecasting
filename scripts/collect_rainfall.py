"""Extract daily rainfall at Taipa Grande from Macao SMG weather reviews.

Each report describes the previous day. SMG flags these automatic observations
as provisionally checked. Monthly comparisons never change the daily values.
"""

import argparse
import calendar
import csv
import io
import re
import time
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen

from pypdf import PdfReader


BASE = "https://cms.smg.gov.mo/uploads/sync/pdf/"
DAY = timedelta(days=1)


def read_page(path, url, page_index, offline):
    """Cache validated PDF files and stop on missing or malformed reports."""
    if path.is_file():
        raw = path.read_bytes()
    else:
        if offline:
            raise FileNotFoundError(f"Missing cached report: {path}")
        time.sleep(0.5)  # One request at a time, with a pause between reports.
        request = Request(url, headers={"Accept": "application/pdf"})
        with urlopen(request, timeout=30) as response:
            raw = response.read()
    if not raw.startswith(b"%PDF") or b"%%EOF" not in raw[-1024:]:
        raise ValueError(f"Invalid or incomplete PDF: {path.name}")
    page = PdfReader(io.BytesIO(raw)).pages[page_index]
    text = "".join(page.extract_text().split())
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return text


def rainfall_mm(text, label):
    # Match the total only, excluding evaporation and peak hourly rain.
    values = re.findall(re.escape(label) + r"([0-9]+(?:\.[0-9]+)?)mm", text)
    if len(values) != 1:
        raise ValueError("Expected one numeric rainfall total in millimetres")
    value = Decimal(values[0])
    if value != value.quantize(Decimal("0.1")):
        raise ValueError("Unexpected rainfall precision. Check the source report.")
    return value


def daily_total(day, cache, offline):
    stamp = day.strftime("%Y%m%d")
    url = f"{BASE}ReviewYesterday/ReviewYesterday_{stamp}.pdf"
    text = read_page(cache / "daily" / f"{stamp}.pdf", url, 0, offline)
    station = f"大潭山觀察站於{day:%m}月{day:%d}日資料"
    issued = day + DAY
    if station not in text or f"{issued:%Y}年{issued:%m}月{issued:%d}日" not in text:
        raise ValueError("Station, observation date or issue date mismatch")
    return rainfall_mm(text, "總雨量Total")


def monthly_total(day, cache, offline):
    stamp = day.strftime("%Y%m")
    url = f"{BASE}CLI/CLI_Month_report/c_resumo_{stamp}.pdf"
    text = read_page(cache / "monthly" / f"{stamp}.pdf", url, 1, offline)
    if f"{day.year}年{day.month}月" not in text:
        raise ValueError("Monthly report date mismatch")
    return rainfall_mm(text, "月總雨量")


def collect(args):
    first, last = args.start, args.end
    if args.check_monthly:
        # Include boundary days for the audit only. Keep the CSV range exact.
        first = first.replace(day=1)
        last = last.replace(day=calendar.monthrange(last.year, last.month)[1])

    rows = []
    running_total = Decimal(0)
    checked = differences = 0
    day = first
    while day <= last:
        try:
            amount = daily_total(day, args.cache_dir, args.offline)
        except Exception as exc:
            raise RuntimeError(f"Cannot read daily report for {day}: {exc}") from exc
        if args.start <= day <= args.end:
            rows.append((day.isoformat(), f"{amount:.1f}"))
        running_total += amount
        if args.check_monthly and (day + DAY).day == 1:
            try:
                published = monthly_total(day, args.cache_dir, args.offline)
            except Exception as exc:
                raise RuntimeError(f"Cannot read monthly report for {day:%Y-%m}: {exc}") from exc
            checked += 1
            if running_total != published:
                differences += 1
                print(f"{day:%Y-%m}  Daily sum {running_total} mm, monthly total {published} mm")
            running_total = Decimal(0)
        day += DAY

    if checked:
        print(f"{checked} months checked, {differences} differences. Daily values retained.")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=date.fromisoformat, default="2023-12-06")
    parser.add_argument("--end", type=date.fromisoformat, default="2026-08-31")
    parser.add_argument("--cache-dir", type=Path, default=Path(".cache/smg"))
    parser.add_argument("--output", type=Path, default=Path("data/rainfall.csv"))
    parser.add_argument("--offline", action="store_true", help="Use cached reports only")
    parser.add_argument("--check-monthly", action="store_true",
                        help="Read full calendar months and compare totals with SMG reports")
    args = parser.parse_args()
    if args.start > args.end:
        parser.error("--start must be on or before --end")

    # Read the entire range before opening the destination. Missing days are
    # errors, since an unknown amount must never be interpreted as a dry day.
    rows = collect(args)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["date", "precipitation_mm"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} observations to {args.output}")


if __name__ == "__main__":
    main()
