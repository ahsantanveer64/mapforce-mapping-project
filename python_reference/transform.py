"""Python reference implementation of the 12 MapForce transformations.

Reads InputFile/Input_Entries.xml, applies the same rules as the
user-defined functions in Mapping/Mapping.mfd, writes
OutputFile/Python_Output_Entries.xml and compares the result with
OutputFile/Expected_Output_Entries.xml.

It also fixes three limitations of the MapForce version (see README):
  - RemoveLeadingZeros matches every key that starts with "RemoveLeadingZeros"
    and works with or without a decimal point
  - Endboss expands numbers with more than one digit, e.g. "(12)"
  - Sorting is numeric and keeps duplicates

Run:  python python_reference/transform.py
Exit code 0 = output matches the expected file, 1 = mismatch.
"""

import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "InputFile" / "Input_Entries.xml"
EXPECTED = ROOT / "OutputFile" / "Expected_Output_Entries.xml"
OUTPUT = ROOT / "OutputFile" / "Python_Output_Entries.xml"


# ---------- helper functions (the "user-defined functions") ----------

def remove_leading_zeros(value):
    """'0000.010' -> '0.010', '00042' -> '42'. Decimal part stays untouched."""
    integer_part, dot, decimal_part = value.partition(".")
    integer_part = integer_part.lstrip("0") or "0"
    return integer_part + dot + decimal_part


def expand(n):
    """expand(1) = '1', expand(n) = '(' + expand(n-1) + ')(' + expand(n-1) + ')'."""
    if n <= 1:
        return "1"
    inner = expand(n - 1)
    return "(" + inner + ")(" + inner + ")"


def expand_all_numbers(value):
    """Replace every number in the string (any length) by its expansion."""
    return re.sub(r"\d+", lambda m: expand(int(m.group())), value)


def format_number(x):
    """20.0 -> '20', 2.5 -> '2.5'."""
    return str(int(x)) if x == int(x) else str(x)


# ---------- one rule per key ----------

def transform(entries):
    """entries: list of (key, [values]). Returns the output list in the same shape."""
    out = []
    sum_done = False

    for key, values in entries:
        if key == "SubString":
            out.append((key, [v[1:7] for v in values]))        # chars 2 to 7

        elif key == "CountValues":
            out.append((key, [str(len(values))]))

        elif key == "Splitting":
            out.append((key, [w for v in values for w in v.split(" ")]))

        elif key == "CountAllUppercaseCharacters":
            out.append((key, [str(sum(len(re.findall(r"[A-Z]", v)) for v in values))]))

        elif key == "DuplicateEntry":
            out.append((key, list(values)))
            out.append((key, list(values)))

        elif key == "FormatDate_Level_3":
            out.append((key, [datetime.strptime(v, "%d.%m.%Y").strftime("%m/%d/%Y")
                              for v in values]))

        elif key == "Sum":
            if not sum_done:                                    # all Sum entries become one
                total = sum(float(v) for k, vs in entries if k == "Sum" for v in vs)
                out.append((key, [format_number(total)]))
                sum_done = True

        elif key.startswith("RemoveLeadingZeros"):
            out.append((key, [remove_leading_zeros(v) for v in values]))

        elif key == "Pattern_Level_3":
            out.append((key, [v for v in values if re.search(r"\d{4,}", v)]))

        elif key == "SortNumericValues":
            out.append((key, sorted(values, key=float)))

        elif key.startswith("Endboss_Test"):
            out.append((key, [expand_all_numbers(v) for v in values]))

    return out


# ---------- XML in and out ----------

def read_entries(path):
    root = ET.parse(path).getroot()
    return [(e.findtext("Key"), [v.text or "" for v in e.findall("Value")])
            for e in root.findall("Entry")]


def write_entries(entries, path):
    root = ET.Element("Entries")
    for key, values in entries:
        entry = ET.SubElement(root, "Entry")
        ET.SubElement(entry, "Key").text = key
        for v in values:
            ET.SubElement(entry, "Value").text = v
    ET.indent(root, space="\t")
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def main():
    result = transform(read_entries(INPUT))
    write_entries(result, OUTPUT)
    expected = read_entries(EXPECTED)

    ok = result == expected
    for (k, v), (ek, ev) in zip(result, expected):
        mark = "OK  " if (k, v) == (ek, ev) else "FAIL"
        print(f"{mark} {k:30} {', '.join(v)}")
    if len(result) != len(expected):
        print(f"FAIL entry count: got {len(result)}, expected {len(expected)}")
        ok = False

    print("\nAll transformations match the expected output." if ok
          else "\nMismatch found.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
