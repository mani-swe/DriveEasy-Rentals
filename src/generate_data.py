import json
import random
from datetime import timedelta
from pathlib import Path
from faker import Faker
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

SEED = 42
NUM_DOCS = 50

RAW_DIR = Path("data/raw_docs")
GT_DIR = Path("data/ground_truth")

VEHICLES = [
    ("Toyota", "Corolla", 2023),
    ("Honda", "Civic", 2024),
    ("Hyundai", "Elantra", 2022),
    ("Kia", "Sportage", 2024),
    ("Ford", "Escape", 2023),
    ("Nissan", "Altima", 2022),
    ("Toyota", "Camry", 2025),
    ("Suzuki", "Swift", 2023),
]

INVOICE_SERVICES = [
    ("Full Synthetic Oil & Filter Change", 65.00, 95.00),
    ("Brake Pad Replacement (Front Axle)", 140.00, 210.00),
    ("4-Wheel Alignment & Tire Rotation", 75.00, 110.00),
    ("Interior & Exterior Fleet Detailing", 50.00, 85.00),
    ("AC System Recharge & Inspection", 90.00, 130.00),
    ("Battery Replacement - Heavy Duty", 120.00, 165.00),
]

RENTAL_CHARGES = [
    ("Daily Vehicle Rental Rate", 45.00, 85.00),
    ("Collision Damage Waiver (CDW)", 15.00, 25.00),
    ("GPS Navigation Add-on", 8.00, 12.00),
    ("Additional Driver Fee", 10.00, 15.00),
    ("Airport Pickup Surcharge", 20.00, 35.00),
]


def format_messy_date(dt, rng: random.Random) -> str:
    """Return the date in one of several realistic formats found in messy docs."""
    style = rng.choice(["iso", "slash", "text"])
    if style == "iso":
        return dt.strftime("%Y-%m-%d")
    if style == "slash":
        return dt.strftime("%m/%d/%Y")
    return dt.strftime("%b %d, %Y")


def build_invoice_record(idx: int, fake: Faker, rng: random.Random, source_format: str):
    doc_id = f"doc_{idx:03d}"
    doc_number = f"INV-2026-{1000 + idx}"
    issue_dt = fake.date_between(start_date="-180d", end_date="today")
    supplier_name = f"{fake.last_name()} {rng.choice(['Auto Care', 'Fleet Parts', 'Motors & Service', 'Tire & Lube'])}"

    has_vehicle = rng.random() > 0.25  # 75% invoices reference a specific fleet car
    if has_vehicle:
        make, model, year = rng.choice(VEHICLES)
        plate = f"{rng.choice(['ABC', 'XYZ', 'DRV', 'KHI', 'ISB'])}-{rng.randint(100, 999)}"
        vehicle = {"make": make, "model": model, "year": year, "license_plate": plate}
    else:
        vehicle = None

    num_items = rng.randint(1, 3)
    chosen_services = rng.sample(INVOICE_SERVICES, k=num_items)
    line_items = []
    for desc, low, high in chosen_services:
        qty = rng.randint(1, 2)
        unit_price = round(rng.uniform(low, high), 2)
        amount = round(qty * unit_price, 2)
        line_items.append({
            "description": desc,
            "quantity": qty,
            "unit_price": unit_price,
            "amount": amount,
        })

    subtotal = round(sum(item["amount"] for item in line_items), 2)
    include_tax = rng.random() > 0.20  # 20% omit separate tax line
    tax = round(subtotal * 0.08, 2) if include_tax else None
    total = round(subtotal + (tax or 0.0), 2)

    gt = {
        "doc_id": doc_id,
        "doc_type": "invoice",
        "source_format": source_format,
        "document_number": doc_number,
        "issue_date": issue_dt.strftime("%Y-%m-%d"),
        "pickup_date": None,
        "return_date": None,
        "party_name": supplier_name,
        "vehicle": vehicle,
        "line_items": line_items,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "currency": "USD",
    }

    # Build messy human-readable text representation
    sep = rng.choice(["=" * 52, "-" * 52, "*" * 48])
    lines = [
        f"{supplier_name.upper()}   --   SUPPLIER INVOICE",
        sep,
        f"Invoice No :   {doc_number}      Date: {format_messy_date(issue_dt, rng)}",
        "Bill To    : DriveEasy Rentals - Fleet Operations",
    ]
    if vehicle:
        lines.append(
            f"Fleet Unit : {vehicle['year']} {vehicle['make']} {vehicle['model']}   [Plate: {vehicle['license_plate']}]"
        )
    else:
        lines.append("Fleet Unit : General Shop Supplies (Bulk)")

    lines.append("")
    lines.append("ITEM DESCRIPTION                          QTY    RATE      AMOUNT")
    lines.append("-" * 66)
    for item in line_items:
        lines.append(
            f"{item['description']:<40}  {item['quantity']:>3}   ${item['unit_price']:>6.2f}   ${item['amount']:>7.2f}"
        )
    lines.append("-" * 66)
    lines.append(f"{'Subtotal:':>55} ${subtotal:>7.2f}")
    if tax is not None:
        lines.append(f"{'Sales Tax (8%):':>55} ${tax:>7.2f}")
    lines.append(f"{'TOTAL DUE (USD):':>55} ${total:>7.2f}")
    lines.append("")
    lines.append("Note: Synthetic sample invoice generated for DriveEasy AI extraction testing.")

    return gt, "\n".join(lines)


def build_rental_record(idx: int, fake: Faker, rng: random.Random, source_format: str):
    doc_id = f"doc_{idx:03d}"
    doc_number = f"RNT-2026-{5000 + idx}"
    issue_dt = fake.date_between(start_date="-180d", end_date="-10d")
    pickup_dt = issue_dt + timedelta(days=rng.randint(0, 3))
    rental_days = rng.randint(2, 7)
    return_dt = pickup_dt + timedelta(days=rental_days)
    customer_name = fake.name()

    make, model, year = rng.choice(VEHICLES)
    plate = f"{rng.choice(['DRV', 'RNT', 'LHR', 'RWP', 'NYC'])}-{rng.randint(100, 999)}"
    vehicle = {"make": make, "model": model, "year": year, "license_plate": plate}

    base_desc, low, high = RENTAL_CHARGES[0]
    daily_rate = round(rng.uniform(low, high), 2)
    line_items = [{
        "description": base_desc,
        "quantity": rental_days,
        "unit_price": daily_rate,
        "amount": round(rental_days * daily_rate, 2),
    }]

    extra_count = rng.randint(0, 2)
    for desc, e_low, e_high in rng.sample(RENTAL_CHARGES[1:], k=extra_count):
        qty = rental_days if "Daily" in desc or "Waiver" in desc or "GPS" in desc else 1
        u_price = round(rng.uniform(e_low, e_high), 2)
        line_items.append({
            "description": desc,
            "quantity": qty,
            "unit_price": u_price,
            "amount": round(qty * u_price, 2),
        })

    subtotal = round(sum(item["amount"] for item in line_items), 2)
    tax = round(subtotal * 0.10, 2)
    total = round(subtotal + tax, 2)

    gt = {
        "doc_id": doc_id,
        "doc_type": "rental_form",
        "source_format": source_format,
        "document_number": doc_number,
        "issue_date": issue_dt.strftime("%Y-%m-%d"),
        "pickup_date": pickup_dt.strftime("%Y-%m-%d"),
        "return_date": return_dt.strftime("%Y-%m-%d"),
        "party_name": customer_name,
        "vehicle": vehicle,
        "line_items": line_items,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "currency": "USD",
    }

    lines = [
        "DRIVEEASY RENTALS  |  CUSTOMER VEHICLE RENTAL AGREEMENT",
        "~" * 58,
        f"Agreement ID : {doc_number}          Issued: {format_messy_date(issue_dt, rng)}",
        f"Customer Name:   {customer_name}",
        f"Pickup Date  : {format_messy_date(pickup_dt, rng)}   -->   Return Date: {format_messy_date(return_dt, rng)}",
        f"Assigned Car : {year} {make} {model} (Plate # {plate})",
        "",
        "CHARGES & ADD-ONS                         QTY/DAYS   RATE      TOTAL",
        "-" * 68,
    ]
    for item in line_items:
        lines.append(
            f"{item['description']:<40}  {item['quantity']:>5}     ${item['unit_price']:>6.2f}   ${item['amount']:>7.2f}"
        )
    lines.append("-" * 68)
    lines.append(f"{'Subtotal:':>57} ${subtotal:>7.2f}")
    lines.append(f"{'Rental Tax (10%):':>57} ${tax:>7.2f}")
    lines.append(f"{'GRAND TOTAL (USD):':>57} ${total:>7.2f}")
    lines.append("")
    lines.append("Customer Signature: ______________________   [SAMPLE DATA - NOT A REAL CUSTOMER]")

    return gt, "\n".join(lines)


def write_pdf(filepath: Path, text: str) -> None:
    c = canvas.Canvas(str(filepath), pagesize=letter)
    c.setFont("Courier", 9.5)
    width, height = letter
    y = height - 50
    for line in text.splitlines():
        c.drawString(40, y, line)
        y -= 14
        if y < 50:
            c.showPage()
            c.setFont("Courier", 9.5)
            y = height - 50
    c.save()


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    GT_DIR.mkdir(parents=True, exist_ok=True)

    # Clean old generated files so dataset stays exact on re-runs
    for old_file in RAW_DIR.glob("doc_*"):
        old_file.unlink()
    for old_file in GT_DIR.glob("doc_*.json"):
        old_file.unlink()

    rng = random.Random(SEED)
    fake = Faker("en_US")
    Faker.seed(SEED)

    pdf_count = 0
    txt_count = 0

    for idx in range(1, NUM_DOCS + 1):
        source_format = "pdf" if idx % 2 == 0 else "txt"
        if idx % 2 == 1:
            gt, content = build_invoice_record(idx, fake, rng, source_format)
        else:
            gt, content = build_rental_record(idx, fake, rng, source_format)

        raw_path = RAW_DIR / f"{gt['doc_id']}.{source_format}"
        gt_path = GT_DIR / f"{gt['doc_id']}.json"

        if source_format == "pdf":
            write_pdf(raw_path, content)
            pdf_count += 1
        else:
            raw_path.write_text(content, encoding="utf-8")
            txt_count += 1

        gt_path.write_text(json.dumps(gt, indent=2), encoding="utf-8")

    print(f"Generated {NUM_DOCS} documents ({pdf_count} PDFs, {txt_count} TXTs) in '{RAW_DIR}'.")
    print(f"Generated {NUM_DOCS} ground-truth JSONs in '{GT_DIR}'.")


if __name__ == "__main__":
    main()