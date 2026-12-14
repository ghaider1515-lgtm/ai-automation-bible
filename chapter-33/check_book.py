from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
import openpyxl
from workbook import build,HERE
from daily33 import inbox_rows

with TemporaryDirectory() as d:
    path = Path(d)/"daily.xlsx"
    build(path)
    for target in (path,HERE/"desk.xlsx"):
        view = openpyxl.load_workbook(target,data_only=True)
        assert [view["Today"][f"B{i}"].value for i in range(4,8)] == [2,1,1,1]
        assert view["Schedule"]["F4"].value=="Conflict"
        for i,row in enumerate(inbox_rows(),4):
            assert view["Inbox"][f"E{i}"].value==row["draft"]
            assert view["Inbox"][f"F{i}"].value==row["folder"]
        book = openpyxl.load_workbook(target,data_only=False)
        assert "COUNTIF" in book["Today"]["B4"].value
        assert "VLOOKUP" in book["Inbox"]["E4"].value
        assert len(book["Inbox"].data_validations.dataValidation)==2
        with ZipFile(target) as z:
            assert not any("externalLinks" in f or "vbaProject" in f for f in z.namelist())
    print("Fresh and distributed workbooks passed formulas, cached values, validation and link checks.")
