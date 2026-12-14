# Run from the extracted companion folder

In PowerShell with the official Python install manager installed, skip the first line if 3.14 is already available.

```powershell
# book-start windows
py install 3.14
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip --version
.\.venv\Scripts\python.exe chapter-11\convert.py
# book-end windows
```

On macOS or Linux use the name of your installed Python 3 interpreter. Check its version first.

```sh
# book-start unix
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip --version
.venv/bin/python chapter-11/convert.py
# book-end unix
```
