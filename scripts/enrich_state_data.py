"""
enrich_state_data.py — Milestone 1.2

Enriches any IRS state inflow or outflow CSV by adding missing state info and
writing a standardised output schema:

    y2_state, y2_state_name, y2_statefips,
    y1_statefips, y1_state, y1_state_name,
    n1, n2, AGI

Lookup source: state_fips.csv — produced by parse_fips.py from the Census
all-geocodes-v2021.csv. State FIPS codes are identical across vintages, so a
single file covers all year-ranges (2021–22 and 2022–23).

Inflow files  (e.g. stateinflow2122.csv):
    y2 = destination state — only y2_statefips present; y2_state and
    y2_state_name must be derived from the FIPS lookup.

Outflow files (e.g. stateoutflow2122.csv):
    y1 = origin state — only y1_statefips present; y1_state and
    y1_state_name must be derived from the FIPS lookup.

Both sides are always re-derived from the lookup so the output is clean and
consistent regardless of the raw IRS labelling.

Usage
-----
    python enrich_state_data.py <input_csv> <output_csv>   # single file
    python enrich_state_data.py                            # batch (all four)
"""

import csv
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
STATE_FIPS_CSV = Path("data/fips/state_fips.csv")

BATCH_FILES: list[tuple[str, str]] = [
    # Inflow
    ("data/original/state_inflow/stateinflow9091.csv",    "data/enriched/state_inflow/stateinflow9091_enriched.csv"),
    ("data/original/state_inflow/stateinflow9192.csv",    "data/enriched/state_inflow/stateinflow9192_enriched.csv"),
    ("data/original/state_inflow/stateinflow9293.csv",    "data/enriched/state_inflow/stateinflow9293_enriched.csv"),
    ("data/original/state_inflow/stateinflow9394.csv",    "data/enriched/state_inflow/stateinflow9394_enriched.csv"),
    ("data/original/state_inflow/stateinflow9495.csv",    "data/enriched/state_inflow/stateinflow9495_enriched.csv"),
    ("data/original/state_inflow/stateinflow9596.csv",    "data/enriched/state_inflow/stateinflow9596_enriched.csv"),
    ("data/original/state_inflow/stateinflow9697.csv",    "data/enriched/state_inflow/stateinflow9697_enriched.csv"),
    ("data/original/state_inflow/stateinflow9798.csv",    "data/enriched/state_inflow/stateinflow9798_enriched.csv"),
    ("data/original/state_inflow/stateinflow9899.csv",    "data/enriched/state_inflow/stateinflow9899_enriched.csv"),
    ("data/original/state_inflow/stateinflow9900.csv",    "data/enriched/state_inflow/stateinflow9900_enriched.csv"),
    ("data/original/state_inflow/stateinflow0001.csv",    "data/enriched/state_inflow/stateinflow0001_enriched.csv"),
    ("data/original/state_inflow/stateinflow0102.csv",    "data/enriched/state_inflow/stateinflow0102_enriched.csv"),
    ("data/original/state_inflow/stateinflow0203.csv",    "data/enriched/state_inflow/stateinflow0203_enriched.csv"),
    ("data/original/state_inflow/stateinflow0304.csv",    "data/enriched/state_inflow/stateinflow0304_enriched.csv"),
    ("data/original/state_inflow/stateinflow0405.csv",    "data/enriched/state_inflow/stateinflow0405_enriched.csv"),
    ("data/original/state_inflow/stateinflow0506.csv",    "data/enriched/state_inflow/stateinflow0506_enriched.csv"),
    ("data/original/state_inflow/stateinflow0607.csv",    "data/enriched/state_inflow/stateinflow0607_enriched.csv"),
    ("data/original/state_inflow/stateinflow0708.csv",    "data/enriched/state_inflow/stateinflow0708_enriched.csv"),
    ("data/original/state_inflow/stateinflow0809.csv",    "data/enriched/state_inflow/stateinflow0809_enriched.csv"),
    ("data/original/state_inflow/stateinflow0910.csv",    "data/enriched/state_inflow/stateinflow0910_enriched.csv"),
    ("data/original/state_inflow/stateinflow1011.csv",    "data/enriched/state_inflow/stateinflow1011_enriched.csv"),
    ("data/original/state_inflow/stateinflow1112.csv",    "data/enriched/state_inflow/stateinflow1112_enriched.csv"),
    ("data/original/state_inflow/stateinflow1213.csv",    "data/enriched/state_inflow/stateinflow1213_enriched.csv"),
    ("data/original/state_inflow/stateinflow1314.csv",    "data/enriched/state_inflow/stateinflow1314_enriched.csv"),
    ("data/original/state_inflow/stateinflow1415.csv",    "data/enriched/state_inflow/stateinflow1415_enriched.csv"),
    ("data/original/state_inflow/stateinflow1516.csv",    "data/enriched/state_inflow/stateinflow1516_enriched.csv"),
    ("data/original/state_inflow/stateinflow1617.csv",    "data/enriched/state_inflow/stateinflow1617_enriched.csv"),
    ("data/original/state_inflow/stateinflow1718.csv",    "data/enriched/state_inflow/stateinflow1718_enriched.csv"),
    ("data/original/state_inflow/stateinflow1819.csv",    "data/enriched/state_inflow/stateinflow1819_enriched.csv"),
    ("data/original/state_inflow/stateinflow1920.csv",    "data/enriched/state_inflow/stateinflow1920_enriched.csv"),
    ("data/original/state_inflow/stateinflow2021.csv",    "data/enriched/state_inflow/stateinflow2021_enriched.csv"),
    ("data/original/state_inflow/stateinflow2122.csv",    "data/enriched/state_inflow/stateinflow2122_enriched.csv"),
    ("data/original/state_inflow/stateinflow2223.csv",    "data/enriched/state_inflow/stateinflow2223_enriched.csv"),
    ("data/original/state_inflow/stateinflow2324.csv",    "data/enriched/state_inflow/stateinflow2324_enriched.csv"),
    # Outflow
    ("data/original/state_outflow/stateoutflow9091.csv",  "data/enriched/state_outflow/stateoutflow9091_enriched.csv"),
    ("data/original/state_outflow/stateoutflow9192.csv",  "data/enriched/state_outflow/stateoutflow9192_enriched.csv"),
    ("data/original/state_outflow/stateoutflow9293.csv",  "data/enriched/state_outflow/stateoutflow9293_enriched.csv"),
    ("data/original/state_outflow/stateoutflow9394.csv",  "data/enriched/state_outflow/stateoutflow9394_enriched.csv"),
    ("data/original/state_outflow/stateoutflow9495.csv",  "data/enriched/state_outflow/stateoutflow9495_enriched.csv"),
    ("data/original/state_outflow/stateoutflow9596.csv",  "data/enriched/state_outflow/stateoutflow9596_enriched.csv"),
    ("data/original/state_outflow/stateoutflow9697.csv",  "data/enriched/state_outflow/stateoutflow9697_enriched.csv"),
    ("data/original/state_outflow/stateoutflow9798.csv",  "data/enriched/state_outflow/stateoutflow9798_enriched.csv"),
    ("data/original/state_outflow/stateoutflow9899.csv",  "data/enriched/state_outflow/stateoutflow9899_enriched.csv"),
    ("data/original/state_outflow/stateoutflow9900.csv",  "data/enriched/state_outflow/stateoutflow9900_enriched.csv"),
    ("data/original/state_outflow/stateoutflow0001.csv",  "data/enriched/state_outflow/stateoutflow0001_enriched.csv"),
    ("data/original/state_outflow/stateoutflow0102.csv",  "data/enriched/state_outflow/stateoutflow0102_enriched.csv"),
    ("data/original/state_outflow/stateoutflow0203.csv",  "data/enriched/state_outflow/stateoutflow0203_enriched.csv"),
    ("data/original/state_outflow/stateoutflow0304.csv",  "data/enriched/state_outflow/stateoutflow0304_enriched.csv"),
    ("data/original/state_outflow/stateoutflow0405.csv",  "data/enriched/state_outflow/stateoutflow0405_enriched.csv"),
    ("data/original/state_outflow/stateoutflow0506.csv",  "data/enriched/state_outflow/stateoutflow0506_enriched.csv"),
    ("data/original/state_outflow/stateoutflow0607.csv",  "data/enriched/state_outflow/stateoutflow0607_enriched.csv"),
    ("data/original/state_outflow/stateoutflow0708.csv",  "data/enriched/state_outflow/stateoutflow0708_enriched.csv"),
    ("data/original/state_outflow/stateoutflow0809.csv",  "data/enriched/state_outflow/stateoutflow0809_enriched.csv"),
    ("data/original/state_outflow/stateoutflow0910.csv",  "data/enriched/state_outflow/stateoutflow0910_enriched.csv"),
    ("data/original/state_outflow/stateoutflow1011.csv",  "data/enriched/state_outflow/stateoutflow1011_enriched.csv"),
    ("data/original/state_outflow/stateoutflow1112.csv",  "data/enriched/state_outflow/stateoutflow1112_enriched.csv"),
    ("data/original/state_outflow/stateoutflow1213.csv",  "data/enriched/state_outflow/stateoutflow1213_enriched.csv"),
    ("data/original/state_outflow/stateoutflow1314.csv",  "data/enriched/state_outflow/stateoutflow1314_enriched.csv"),
    ("data/original/state_outflow/stateoutflow1415.csv",  "data/enriched/state_outflow/stateoutflow1415_enriched.csv"),
    ("data/original/state_outflow/stateoutflow1516.csv",  "data/enriched/state_outflow/stateoutflow1516_enriched.csv"),
    ("data/original/state_outflow/stateoutflow1617.csv",  "data/enriched/state_outflow/stateoutflow1617_enriched.csv"),
    ("data/original/state_outflow/stateoutflow1718.csv",  "data/enriched/state_outflow/stateoutflow1718_enriched.csv"),
    ("data/original/state_outflow/stateoutflow1819.csv",  "data/enriched/state_outflow/stateoutflow1819_enriched.csv"),
    ("data/original/state_outflow/stateoutflow1920.csv",  "data/enriched/state_outflow/stateoutflow1920_enriched.csv"),
    ("data/original/state_outflow/stateoutflow2021.csv",  "data/enriched/state_outflow/stateoutflow2021_enriched.csv"),
    ("data/original/state_outflow/stateoutflow2122.csv",  "data/enriched/state_outflow/stateoutflow2122_enriched.csv"),
    ("data/original/state_outflow/stateoutflow2223.csv",  "data/enriched/state_outflow/stateoutflow2223_enriched.csv"),
    ("data/original/state_outflow/stateoutflow2324.csv",  "data/enriched/state_outflow/stateoutflow2324_enriched.csv"),
]

# Special FIPS codes not present in state_fips.csv
SPECIAL_FIPS: dict[str, tuple[str, str]] = {
    "00": ("US",    "United States"),
    "57": ("FR",    "Foreign"),
    "96": ("US+FO", "Total Migration-US and Foreign"),
    "97": ("US",    "Total Migration-US"),
    "98": ("FO",    "Total Migration-Foreign"),
}

# Standardised output schema — identical for inflow and outflow
OUTPUT_FIELDS = [
    "y2_state", "y2_state_name", "y2_statefips",
    "y1_statefips", "y1_state", "y1_state_name",
    "n1", "n2", "AGI",
]


# ---------------------------------------------------------------------------
# FIPS lookup
# ---------------------------------------------------------------------------
def load_state_fips(path: Path = STATE_FIPS_CSV) -> dict[str, tuple[str, str]]:
    """Load state_fips.csv + special codes → {fips: (postal, name)}."""
    lookup: dict[str, tuple[str, str]] = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            fips = row["fips_code"].strip().zfill(2)
            lookup[fips] = (row["state_postal"].strip(), row["state_name"].strip())
    lookup.update(SPECIAL_FIPS)
    return lookup


def get_state_info(raw_fips: str, lookup: dict[str, tuple[str, str]]) -> tuple[str, str]:
    """Return (postal, name) for a state FIPS code (padded or un-padded)."""
    return lookup.get(raw_fips.strip().zfill(2), ("", ""))


# ---------------------------------------------------------------------------
# Column normalization for pre-0809 IRS format
# ---------------------------------------------------------------------------

# Pre-0809 IRS state files use different column names.
# Inflow files:  State_Code_Dest (y2), County_Code_Dest, State_Code_Origin (y1),
#                County_Code_Origin, State_Abbrv (y1_state), State_Name (y1_state_name),
#                Return_Num (n1), Exmpt_Num (n2), Aggr_AGI (AGI)
# Outflow files: State_Code_Origin (y1), County_Code_Origin, State_Code_Dest (y2),
#                County_Code_Dest, State_Abbrv (y2_state), State_Name (y2_state_name),
#                Return_Num (n1), Exmpt_Num (n2), Aggr_AGI (AGI)

def is_legacy_format(fieldnames: list[str]) -> bool:
    """Return True if the file uses pre-0809 IRS column names."""
    return "State_Code_Dest" in fieldnames or "State_Code_Origin" in fieldnames


def detect_legacy_direction(fieldnames: list[str]) -> str:
    """Detect direction from pre-0809 column order.
    Inflow:  first column = State_Code_Dest
    Outflow: first column = State_Code_Origin
    """
    if fieldnames[0] == "State_Code_Dest":
        return "inflow"
    return "outflow"


def normalize_legacy_state_row(row: dict, direction: str) -> dict:
    """Map pre-0809 column names to the standard y1/y2 naming convention."""
    if direction == "inflow":
        return {
            "y2_statefips": row["State_Code_Dest"],
            "y1_statefips": row["State_Code_Origin"],
            "y1_state":     row.get("State_Abbrv", ""),
            "y1_state_name": row.get("State_Name", ""),
            "n1":           row["Return_Num"],
            "n2":           row["Exmpt_Num"],
            "AGI":          row["Aggr_AGI"],
        }
    else:  # outflow
        return {
            "y1_statefips": row["State_Code_Origin"],
            "y2_statefips": row["State_Code_Dest"],
            "y2_state":     row.get("State_Abbrv", ""),
            "y2_state_name": row.get("State_Name", ""),
            "n1":           row["Return_Num"],
            "n2":           row["Exmpt_Num"],
            "AGI":          row["Aggr_AGI"],
        }


# ---------------------------------------------------------------------------
# Direction detection
# ---------------------------------------------------------------------------
def detect_direction(fieldnames: list[str]) -> str:
    """
    Return 'inflow' or 'outflow' by inspecting which state columns are present.

    Inflow  → raw file has y1_state / y1_state_name (origin info already there)
              but is missing y2_state / y2_state_name for the destination.
    Outflow → raw file has y2_state / y2_state_name (destination info already there)
              but is missing y1_state / y1_state_name for the origin.
    """
    # Pre-0809 legacy format detection
    if is_legacy_format(fieldnames):
        return detect_legacy_direction(fieldnames)

    has_y1_state = "y1_state" in fieldnames
    has_y2_state = "y2_state" in fieldnames
    if has_y1_state and not has_y2_state:
        return "inflow"
    if has_y2_state and not has_y1_state:
        return "outflow"
    # Fallback: first column convention (inflow: y2_statefips first)
    return "inflow" if fieldnames[0].startswith("y2") else "outflow"


# ---------------------------------------------------------------------------
# Core enrichment
# ---------------------------------------------------------------------------
def enrich(
    input_path: str | Path,
    output_path: str | Path,
    lookup: dict[str, tuple[str, str]],
) -> int:
    """
    Read *input_path*, produce the standardised 9-column output in *output_path*.
    Returns the number of data rows written.
    """
    input_path = Path(input_path)
    output_path = Path(output_path)
    missing: set[tuple[str, str]] = set()
    rows_written = 0

    with (
        # utf-8-sig drops the byte-order mark the IRS puts at the start of the
        # 2023-24 files (it would otherwise corrupt the first column name) and
        # reads every earlier file exactly as plain utf-8 does.
        open(input_path, newline="", encoding="utf-8-sig") as fh_in,
        open(output_path, "w", newline="", encoding="utf-8") as fh_out,
    ):
        reader = csv.DictReader(fh_in)
        if not reader.fieldnames:
            raise ValueError(f"Empty or header-less file: {input_path}")

        raw_fields = list(reader.fieldnames)
        legacy = is_legacy_format(raw_fields)
        direction = detect_direction(raw_fields)
        fmt_tag = " [LEGACY]" if legacy else ""
        print(f"  [{direction}]{fmt_tag} {input_path.name}")

        writer = csv.DictWriter(fh_out, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()

        for raw_row in reader:
            # Normalize legacy column names to the standard y1/y2 format
            row = normalize_legacy_state_row(raw_row, direction) if legacy else raw_row

            # Zero-pad to canonical 2-digit width so the writer always
            # outputs a string like "01" rather than the raw integer "1".
            y2_sf = row["y2_statefips"].strip().zfill(2)
            y1_sf = row["y1_statefips"].strip().zfill(2)

            # Derive both sides from lookup (clean, consistent values)
            y2_state, y2_state_name = get_state_info(y2_sf, lookup)
            y1_state, y1_state_name = get_state_info(y1_sf, lookup)

            # A code the lookup doesn't know is a typo or a new IRS convention
            for side, sf in (("y2", y2_sf), ("y1", y1_sf)):
                if sf not in lookup:
                    missing.add((side, sf))

            # MATHEMATICAL IDENTIFIER FOR NON-MIGRANTS
            is_non_migrant = (y1_sf == y2_sf and y1_sf not in SPECIAL_FIPS)

            # Fallback to raw file values only for the side that already had data
            if not y2_state and direction == "outflow":
                y2_state = row.get("y2_state", "")
                y2_state_name = row.get("y2_state_name", "")
            if not y1_state and direction == "inflow":
                y1_state = row.get("y1_state", "")
                y1_state_name = row.get("y1_state_name", "")

            # If it's a non-migrant row, FORCE the label so script.js can find it.
            # Otherwise, preserve other special totals.
            if direction == "inflow":
                raw_y1_name = row.get("y1_state_name", "")
                if is_non_migrant:
                    y1_state_name = f"{y1_state} Non-migrants" if y1_state else "Non-migrants"
                elif any(sub in raw_y1_name for sub in ["Total Migration-Same State", "Total Migration-US and Foreign"]):
                    y1_state_name = raw_y1_name
            elif direction == "outflow":
                raw_y2_name = row.get("y2_state_name", "")
                if is_non_migrant:
                    y2_state_name = f"{y2_state} Non-migrants" if y2_state else "Non-migrants"
                elif any(sub in raw_y2_name for sub in ["Total Migration-Same State", "Total Migration-US and Foreign"]):
                    y2_state_name = raw_y2_name

            writer.writerow({
                "y2_state":      y2_state,
                "y2_state_name": y2_state_name,
                "y2_statefips":  y2_sf,
                "y1_statefips":  y1_sf,
                "y1_state":      y1_state,
                "y1_state_name": y1_state_name,
                "n1":            row["n1"],
                "n2":            row["n2"],
                "AGI":           row.get("AGI", row.get("agi", "")),
            })
            rows_written += 1

    if missing:
        sample = sorted(missing)[:10]
        print(f"    WARNING: unresolved FIPS codes: {sample}")

    return rows_written


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> None:
    if len(sys.argv) == 3:
        # ── Single-file mode ──────────────────────────────────────────────
        if not STATE_FIPS_CSV.exists():
            sys.exit(f"ERROR: {STATE_FIPS_CSV} not found. Run parse_fips.py first.")
        lookup = load_state_fips()
        n = enrich(sys.argv[1], sys.argv[2], lookup)
        print(f"  Wrote {n:,} rows → {sys.argv[2]}")

    elif len(sys.argv) == 1:
        # ── Batch mode ────────────────────────────────────────────────────
        if not STATE_FIPS_CSV.exists():
            sys.exit(f"ERROR: {STATE_FIPS_CSV} not found. Run parse_fips.py first.")
        lookup = load_state_fips()
        print(f"Loaded {len(lookup)} FIPS entries (including special codes)\n")

        for src, dst in BATCH_FILES:
            if not Path(src).exists():
                print(f"  SKIP: {src} not found")
                continue
            n = enrich(src, dst, lookup)
            print(f"    → {n:,} rows written ✓\n")

        print("Done.")

    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
