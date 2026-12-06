"""
Rule-based verification engine for IDGuard AI – Fake ID Card Detector.

Uses only Python standard library modules (json, re, datetime, io, pathlib)
and Pillow for in-memory image inspection and synthetic demo card rendering.
No uploaded images or personal data are persisted to disk.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import re
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "database.json"
DEFAULT_ID_PATTERN = r"^IDG-\d{4}-\d{4}$"
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG"}


def normalize_text(value: str | None) -> str:
    """Normalize text by stripping outer whitespace and collapsing inner spaces."""
    if not value:
        return ""
    return re.sub(r"\s+", " ", value.strip()).casefold()


def parse_iso_date(value: str | dt.date | None) -> dt.date | None:
    """Parse a YYYY-MM-DD string or date object into a datetime.date."""
    if value is None:
        return None
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    cleaned = str(value).strip()
    if not cleaned:
        return None
    try:
        return dt.date.fromisoformat(cleaned)
    except ValueError:
        return None


def load_database(db_path: Path | str = DEFAULT_DB_PATH) -> dict[str, Any]:
    """Load the synthetic JSON reference database from disk."""
    path = Path(db_path)
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return data


def inspect_image_in_memory(
    image_bytes: bytes | None,
    filename: str | None = None,
) -> dict[str, Any]:
    """
    Inspect an uploaded ID card image strictly in memory using Pillow.

    Returns technical metadata and rule-based image checks without saving to disk.
    """
    if not image_bytes:
        return {
            "provided": False,
            "valid_image": False,
            "filename": filename or "None",
            "format": None,
            "width": 0,
            "height": 0,
            "mode": None,
            "size_kb": 0.0,
            "aspect_ratio": None,
            "warnings": ["No ID card image uploaded; visual inspection could not be performed."],
            "error": None,
        }

    size_kb = round(len(image_bytes) / 1024, 2)
    warnings: list[str] = []

    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            img.verify()
        with Image.open(io.BytesIO(image_bytes)) as img:
            img_format = (img.format or "").upper()
            width, height = img.size
            mode = img.mode
    except Exception as exc:
        return {
            "provided": True,
            "valid_image": False,
            "filename": filename or "uploaded_image",
            "format": None,
            "width": 0,
            "height": 0,
            "mode": None,
            "size_kb": size_kb,
            "aspect_ratio": None,
            "warnings": [f"Uploaded file could not be decoded as a valid image ({exc})."],
            "error": str(exc),
        }

    if img_format not in ALLOWED_IMAGE_FORMATS:
        warnings.append(
            f"Unsupported image format '{img_format}'. Expected JPG, JPEG, or PNG."
        )

    aspect_ratio = round(width / height, 2) if height > 0 else 0.0
    if width < 300 or height < 180:
        warnings.append(
            f"Low image resolution ({width}x{height}px). Authentic scans are typically >= 300x180px."
        )

    if aspect_ratio and not (0.55 <= aspect_ratio <= 2.1):
        warnings.append(
            f"Unusual aspect ratio ({aspect_ratio}:1) for a standard ID card layout."
        )

    return {
        "provided": True,
        "valid_image": img_format in ALLOWED_IMAGE_FORMATS and width > 0 and height > 0,
        "filename": filename or "uploaded_image",
        "format": img_format,
        "width": width,
        "height": height,
        "mode": mode,
        "size_kb": size_kb,
        "aspect_ratio": aspect_ratio,
        "warnings": warnings,
        "error": None,
    }


def verify_id_card(
    *,
    full_name: str,
    id_number: str,
    institution_name: str,
    date_of_birth: str | dt.date | None,
    expiry_date: str | dt.date | None,
    image_bytes: bytes | None = None,
    image_filename: str | None = None,
    db_path: Path | str = DEFAULT_DB_PATH,
    reference_date: dt.date | None = None,
) -> dict[str, Any]:
    """
    Execute the rule-based ID verification pipeline and return structured results.
    """
    today = reference_date or dt.date.today()
    db = load_database(db_path)
    id_pattern = db.get("metadata", {}).get("id_format_pattern", DEFAULT_ID_PATTERN)
    records: list[dict[str, Any]] = db.get("records", [])

    passed_checks: list[str] = []
    failed_checks: list[str] = []
    warnings: list[str] = []
    reasons: list[str] = []

    raw_name = (full_name or "").strip()
    raw_id = (id_number or "").strip()
    norm_id = raw_id.upper()
    raw_inst = (institution_name or "").strip()
    dob_parsed = parse_iso_date(date_of_birth)
    expiry_parsed = parse_iso_date(expiry_date)
    dob_str = dob_parsed.isoformat() if dob_parsed else str(date_of_birth or "").strip()
    expiry_str = expiry_parsed.isoformat() if expiry_parsed else str(expiry_date or "").strip()

    risk_score = 0
    strong_fake_signals = 0
    suspicious_signals = 0

    # 1. Mandatory fields check
    missing_fields: list[str] = []
    if not raw_name:
        missing_fields.append("Full Name")
    if not raw_id:
        missing_fields.append("ID Number")
    if not raw_inst:
        missing_fields.append("Institution Name")
    if not dob_str:
        missing_fields.append("Date of Birth")
    if not expiry_str:
        missing_fields.append("Expiry Date")

    if missing_fields:
        failed_checks.append(
            f"Mandatory Fields Check: Missing {', '.join(missing_fields)}."
        )
        reasons.append(
            f"Incomplete submission: required field(s) missing ({', '.join(missing_fields)})."
        )
        suspicious_signals += 1
        risk_score += min(35, 10 * len(missing_fields))
    else:
        passed_checks.append("Mandatory Fields Check: All 5 required identity fields provided.")

    # 2. Image inspection check (in-memory only)
    image_info = inspect_image_in_memory(image_bytes, image_filename)
    if not image_info["provided"]:
        failed_checks.append("ID Card Image Check: No ID card image uploaded.")
        reasons.append("No ID card image was provided for visual and format verification.")
        warnings.extend(image_info["warnings"])
        suspicious_signals += 1
        risk_score += 20
    elif not image_info["valid_image"]:
        failed_checks.append("ID Card Image Check: Invalid or corrupted image file.")
        reasons.append("Uploaded image failed Pillow integrity/format validation.")
        warnings.extend(image_info["warnings"])
        suspicious_signals += 1
        risk_score += 25
    else:
        passed_checks.append(
            f"ID Card Image Check: Valid {image_info['format']} image "
            f"({image_info['width']}x{image_info['height']}px, {image_info['size_kb']} KB)."
        )
        if image_info["warnings"]:
            warnings.extend(image_info["warnings"])
            risk_score += 8

    # 3. ID number regex format check
    if raw_id:
        if re.fullmatch(id_pattern, norm_id):
            passed_checks.append(
                f"ID Format Validation: '{norm_id}' matches standard pattern ({id_pattern})."
            )
        else:
            failed_checks.append(
                f"ID Format Validation: '{raw_id}' does not match expected pattern ({id_pattern})."
            )
            reasons.append(
                f"ID number '{raw_id}' violates the expected credential syntax ({id_pattern})."
            )
            suspicious_signals += 1
            risk_score += 20

    # 4. Date parsing & sanity checks
    dates_valid = True
    if dob_str:
        if dob_parsed is None:
            dates_valid = False
            failed_checks.append("Date of Birth Format: Invalid date format (expected YYYY-MM-DD).")
            reasons.append("Date of birth could not be parsed as a valid calendar date.")
            suspicious_signals += 1
            risk_score += 15
        elif dob_parsed >= today:
            dates_valid = False
            failed_checks.append("Date of Birth Sanity: Date of birth is not in the past.")
            reasons.append("Date of birth cannot be today or in the future.")
            strong_fake_signals += 1
            risk_score += 35
        else:
            age_years = (today - dob_parsed).days / 365.25
            if age_years < 13 or age_years > 110:
                warnings.append(
                    f"Unusual holder age calculated from DOB ({age_years:.1f} years)."
                )
                risk_score += 10
            passed_checks.append(f"Date of Birth Validation: Valid past date ({dob_parsed.isoformat()}).")

    is_expired = False
    if expiry_str:
        if expiry_parsed is None:
            dates_valid = False
            failed_checks.append("Expiry Date Format: Invalid date format (expected YYYY-MM-DD).")
            reasons.append("Expiry date could not be parsed as a valid calendar date.")
            suspicious_signals += 1
            risk_score += 15
        elif expiry_parsed < today:
            is_expired = True
            days_past = (today - expiry_parsed).days
            failed_checks.append(
                f"Expiry Date Check: Credential expired on {expiry_parsed.isoformat()} ({days_past} days ago)."
            )
            reasons.append(f"Submitted credential is expired as of {today.isoformat()}.")
            warnings.append("Expired credentials must not be accepted for active access.")
            suspicious_signals += 1
            risk_score += 35
        else:
            days_left = (expiry_parsed - today).days
            passed_checks.append(
                f"Expiry Date Check: Valid until {expiry_parsed.isoformat()} ({days_left} days remaining)."
            )
            if days_left <= 30:
                warnings.append(f"Credential is nearing expiration ({days_left} days left).")

    # 5. Reference database matching
    matched_record: dict[str, Any] | None = None
    if norm_id:
        for rec in records:
            if rec.get("id_number", "").strip().upper() == norm_id:
                matched_record = rec
                break

    if not norm_id:
        reasons.append("Reference database lookup skipped because ID number was not provided.")
    elif matched_record is None:
        failed_checks.append(
            f"Reference Database Lookup: ID '{norm_id}' not found in trusted registry."
        )
        reasons.append(
            f"No reference record exists for ID '{norm_id}'. Identity could not be corroborated."
        )
        warnings.append("Unrecognized ID number — treat as unverified pending manual review.")
        suspicious_signals += 1
        risk_score += 45
    else:
        passed_checks.append(
            f"Reference Database Lookup: ID '{norm_id}' located in synthetic reference registry."
        )
        rec_status = str(matched_record.get("status", "")).strip().lower()

        # 5a. Revoked check
        if rec_status == "revoked":
            rev_reason = matched_record.get(
                "revocation_reason", "Credential marked as revoked in registry."
            )
            failed_checks.append("Revocation Status Check: Credential is REVOKED.")
            reasons.append(f"Registry status is REVOKED: {rev_reason}")
            warnings.append("CRITICAL: Do not honor revoked credentials; escalate to security.")
            strong_fake_signals += 1
            risk_score += 85
        elif rec_status == "expired":
            if not is_expired:
                is_expired = True
                failed_checks.append("Registry Status Check: Registry marks credential as EXPIRED.")
                reasons.append("Reference database indicates this credential has expired.")
                suspicious_signals += 1
                risk_score += 35
            else:
                warnings.append("Registry status confirms credential is expired.")
        elif rec_status == "active":
            passed_checks.append("Revocation Status Check: Credential status is ACTIVE (not revoked).")
        else:
            warnings.append(f"Unusual registry status '{rec_status}' encountered.")
            suspicious_signals += 1
            risk_score += 20

        # 5b. Full name comparison
        if raw_name:
            if normalize_text(raw_name) == normalize_text(matched_record.get("full_name")):
                passed_checks.append("Full Name Match: Matches reference registry.")
            else:
                failed_checks.append(
                    f"Full Name Match: Submitted '{raw_name}' does not match registry record."
                )
                reasons.append(
                    "Confirmed identity mismatch: submitted full name conflicts with reference registry."
                )
                strong_fake_signals += 1
                risk_score += 45

        # 5c. Institution comparison
        if raw_inst:
            if normalize_text(raw_inst) == normalize_text(matched_record.get("institution_name")):
                passed_checks.append("Institution Match: Matches reference registry.")
            else:
                failed_checks.append(
                    f"Institution Match: Submitted '{raw_inst}' does not match registry record."
                )
                reasons.append(
                    "Confirmed institution mismatch: issuing organization conflicts with reference registry."
                )
                strong_fake_signals += 1
                risk_score += 40

        # 5d. DOB comparison
        if dob_parsed is not None:
            if dob_parsed.isoformat() == matched_record.get("date_of_birth"):
                passed_checks.append("Date of Birth Match: Matches reference registry.")
            else:
                failed_checks.append(
                    "Date of Birth Match: Submitted DOB does not match registry record."
                )
                reasons.append(
                    "Confirmed DOB mismatch: submitted date of birth conflicts with reference registry."
                )
                strong_fake_signals += 1
                risk_score += 35

        # 5e. Expiry date comparison against registry
        if expiry_parsed is not None:
            if expiry_parsed.isoformat() == matched_record.get("expiry_date"):
                passed_checks.append("Expiry Date Registry Match: Matches reference registry.")
            else:
                failed_checks.append(
                    "Expiry Date Registry Match: Submitted expiry date differs from registry record."
                )
                reasons.append(
                    "Possible card tampering: expiry date on credential does not match registry."
                )
                strong_fake_signals += 1
                risk_score += 40

    # 6. Final classification & risk score normalization
    if strong_fake_signals > 0:
        classification = "FAKE"
        risk_score = max(75, min(100, risk_score))
    elif suspicious_signals > 0 or not dates_valid:
        classification = "SUSPICIOUS"
        risk_score = max(35, min(74, risk_score))
    else:
        classification = "GENUINE"
        risk_score = max(0, min(20, risk_score))
        reasons.append(
            "All mandatory fields, format rules, validity dates, and registry comparisons passed."
        )

    return {
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "classification": classification,
        "risk_score": risk_score,
        "passed_checks": passed_checks,
        "failed_checks": failed_checks,
        "warnings": warnings,
        "reasons": reasons,
        "summary": {
            "passed_count": len(passed_checks),
            "failed_count": len(failed_checks),
            "warning_count": len(warnings),
            "registry_matched": matched_record is not None,
        },
        "submitted_metadata": {
            "full_name": raw_name,
            "id_number": norm_id,
            "institution_name": raw_inst,
            "date_of_birth": dob_parsed.isoformat() if dob_parsed else dob_str,
            "expiry_date": expiry_parsed.isoformat() if expiry_parsed else expiry_str,
        },
        "image_inspection": {
            "provided": image_info["provided"],
            "valid_image": image_info["valid_image"],
            "filename": image_info["filename"],
            "format": image_info["format"],
            "dimensions": (
                f"{image_info['width']}x{image_info['height']}"
                if image_info["width"]
                else None
            ),
            "size_kb": image_info["size_kb"],
            "aspect_ratio": image_info["aspect_ratio"],
        },
        "disclaimer": "This is a demonstration prototype and does not authenticate official government IDs.",
    }


def generate_demo_card_image(
    *,
    full_name: str,
    id_number: str,
    institution_name: str,
    date_of_birth: str,
    expiry_date: str,
    accent_hex: str = "#00F5D4",
    badge_label: str = "SYNTHETIC DEMO CARD",
) -> bytes:
    """
    Generate an in-memory PNG ID card mockup using Pillow for Demo Mode.
    Never writes files to disk.
    """
    width, height = 760, 460
    img = Image.new("RGB", (width, height), "#0B132B")
    draw = ImageDraw.Draw(img)

    # Subtle cyber card frame and header band
    draw.rounded_rectangle(
        [(12, 12), (width - 12, height - 12)],
        radius=20,
        fill="#111B33",
        outline=accent_hex,
        width=3,
    )
    draw.rectangle([(15, 15), (width - 15, 92)], fill="#162447")
    draw.line([(15, 92), (width - 15, 92)], fill=accent_hex, width=2)

    try:
        font_title = ImageFont.truetype("arial.ttf", 26)
        font_sub = ImageFont.truetype("arial.ttf", 17)
        font_label = ImageFont.truetype("arial.ttf", 15)
        font_val = ImageFont.truetype("arial.ttf", 21)
    except OSError:
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()
        font_label = ImageFont.load_default()
        font_val = ImageFont.load_default()

    draw.text(
        (36, 30),
        (institution_name or "UNVERIFIED INSTITUTION").upper()[:36],
        fill="#F8FAFC",
        font=font_title,
    )
    draw.text((36, 64), badge_label, fill=accent_hex, font=font_label)

    # Synthetic avatar placeholder box
    draw.rounded_rectangle(
        [(36, 122), (206, 316)],
        radius=12,
        fill="#1E293B",
        outline="#334155",
        width=2,
    )
    draw.ellipse([(83, 152), (159, 228)], fill="#334155", outline=accent_hex, width=2)
    draw.pieslice([(63, 232), (179, 326)], start=180, end=360, fill="#334155")
    draw.text((64, 328), "SYNTHETIC ID", fill="#94A3B8", font=font_label)

    # Identity fields
    fields = [
        ("FULL NAME", full_name or "N/A"),
        ("ID NUMBER", id_number or "N/A"),
        ("DATE OF BIRTH", date_of_birth or "N/A"),
        ("EXPIRY DATE", expiry_date or "N/A"),
    ]
    y_pos = 122
    for label, value in fields:
        draw.text((238, y_pos), label, fill="#94A3B8", font=font_label)
        draw.text((238, y_pos + 20), str(value)[:34], fill="#F1F5F9", font=font_val)
        y_pos += 66

    # Footer strip
    draw.line([(36, 396), (width - 36, 396)], fill="#1E293B", width=2)
    draw.text(
        (36, 412),
        "IDGUARD AI PROTOTYPE  |  SYNTHETIC TEST CREDENTIAL  |  NOT AN OFFICIAL ID",
        fill="#64748B",
        font=font_sub,
    )

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def get_demo_presets() -> dict[str, dict[str, Any]]:
    """Return prefilled synthetic scenarios covering GENUINE, SUSPICIOUS, and FAKE."""
    return {
        "Genuine — Valid Researcher (Elena Vance)": {
            "expected_outcome": "GENUINE",
            "description": "Active synthetic record matching all registry fields and valid expiry.",
            "full_name": "Elena Vance",
            "id_number": "IDG-2025-1042",
            "institution_name": "CyberSec Institute",
            "date_of_birth": "1999-04-18",
            "expiry_date": "2028-12-31",
            "accent_hex": "#10B981",
            "badge_label": "VERIFIED CREDENTIAL MOCKUP",
            "include_image": True,
        },
        "Genuine — Valid Fellow (Marcus Chen)": {
            "expected_outcome": "GENUINE",
            "description": "Second valid synthetic record with active status and matching details.",
            "full_name": "Marcus Chen",
            "id_number": "IDG-2026-2088",
            "institution_name": "Meridian Tech University",
            "date_of_birth": "2001-09-22",
            "expiry_date": "2029-05-15",
            "accent_hex": "#10B981",
            "badge_label": "VERIFIED CREDENTIAL MOCKUP",
            "include_image": True,
        },
        "Suspicious — Unknown ID Number": {
            "expected_outcome": "SUSPICIOUS",
            "description": "Well-formed ID card whose ID number does not exist in the reference database.",
            "full_name": "Jordan Mercer",
            "id_number": "IDG-2026-9940",
            "institution_name": "Pacific Cyber College",
            "date_of_birth": "2000-03-12",
            "expiry_date": "2028-11-30",
            "accent_hex": "#F59E0B",
            "badge_label": "UNREGISTERED DEMO CARD",
            "include_image": True,
        },
        "Suspicious — Expired Credential (Priya Nair)": {
            "expected_outcome": "SUSPICIOUS",
            "description": "Matches registry identity fields, but the credential has already expired.",
            "full_name": "Priya Nair",
            "id_number": "IDG-2021-0419",
            "institution_name": "Apex Engineering College",
            "date_of_birth": "1998-11-05",
            "expiry_date": "2024-06-30",
            "accent_hex": "#F59E0B",
            "badge_label": "EXPIRED DEMO CARD",
            "include_image": True,
        },
        "Fake — Revoked Credential (Victor Drago)": {
            "expected_outcome": "FAKE",
            "description": "ID number is flagged as REVOKED in the reference security database.",
            "full_name": "Victor Drago",
            "id_number": "IDG-2024-7731",
            "institution_name": "Northbridge Academy",
            "date_of_birth": "1997-02-14",
            "expiry_date": "2028-03-10",
            "accent_hex": "#EF4444",
            "badge_label": "REVOKED DEMO CARD",
            "include_image": True,
        },
        "Fake — Mismatched Record (Identity Tampering)": {
            "expected_outcome": "FAKE",
            "description": "Uses IDG-2025-5510 (Sarah Jenkins) with altered holder name and institution.",
            "full_name": "Devon Cross",
            "id_number": "IDG-2025-5510",
            "institution_name": "ShadowNet Corp",
            "date_of_birth": "1995-01-09",
            "expiry_date": "2028-08-31",
            "accent_hex": "#EF4444",
            "badge_label": "TAMPERED DEMO CARD",
            "include_image": True,
        },
    }
