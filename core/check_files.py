"""Offline acceptance test for the 3.6 fictional workbook and a live dispatch record."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import evidence
from verify_files import check, read

DATA = [("North",38,65),("South",86,49),("West",12,12)]


def specification(record):
    if evidence.verify(record) != "REVIEWED_DRAFT":
        raise ValueError("Local approval required")
    if record["assignment"] != {"goal":"Calculate the signed inventory change in boxes for each warehouse.","inputs":"North opened with 38 boxes and closed with 65. South opened with 86 and closed with 49. West opened with 12 and closed with 12.","output":"Return only three comma-separated integers in North, South, West order in result. Use a minus for losses, no plus for gains, no labels.","checks":"Subtract opening from closing for each warehouse. Show all three calculations in evidence only.","limits":"Text only. Use supplied inputs only."}:
        raise ValueError("Unexpected assignment")
    cells = dict(B2="Stock change by warehouse", B3="Inventory", B5="Warehouse",
                 C5="Opening boxes", D5="Closing boxes", E5="Change in boxes")
    result = []
    for i, (name, start, end) in enumerate(DATA, 6):
        result.append(str(end-start))
        cells.update({f"B{i}":name, f"C{i}":start, f"D{i}":end,
                      f"E{i}":dict(formula=f'=IF(COUNT(C{i}:D{i})=2,D{i}-C{i},"Missing input")',
                                   value=end-start)})
    if record["worker"]["result"].replace(" ","") != ",".join(result):
        raise ValueError("Local answer disagrees with source counts")
    return dict(record_digest=evidence.digest(record), files={"inventory.xlsx":{"Inventory":cells}})


def run(record, good, wrong):
    spec = specification(record)
    receipt = check(record,spec,good)
    if receipt["status"] != "VERIFIED_FILES":
        raise ValueError(receipt)
    cases = {"changed_input":check(record,spec,wrong),
             "wrong_version":check(record,dict(spec,record_digest="stale"),good),
             "changed_receipt":check(record,spec,good,dict(receipt,files={}))}
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        cases["missing"] = check(record,spec,root)
        (root/"inventory.xlsx").write_bytes(b"not a workbook")
        cases["corrupt"] = check(record,spec,root)
    if (any(c["status"] != "BLOCKED" for c in cases.values())
            or "D7" not in cases["changed_input"]["reason"]
            or check(record,spec,good,receipt) != receipt):
        raise ValueError(cases)
    print(json.dumps(dict(receipt=receipt,negative_tests=cases),indent=2))


if __name__ == "__main__":
    run(read(Path(sys.argv[1])), Path(sys.argv[2]), Path(sys.argv[3]))
