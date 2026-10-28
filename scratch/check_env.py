import os, subprocess, sys

candidates = [
    sys.executable,
    r'C:\Program Files\Python310\python.exe',
    r'C:\Users\MD SALMAN.A\AppData\Local\Programs\Python\Python311\python.exe',
    r'C:\Anaconda3\python.exe',
]
modules = ["reportlab", "docx", "pptx", "matplotlib", "fitz", "weasyprint", "fpdf2", "fpdf", "pypdf", "PyPDF2"]

for c in set(candidates):
    if os.path.exists(c):
        print("Interpreter:", c)
        code = f"""
import sys, importlib.util
print('  Version:', sys.version.split()[0])
for m in {modules}:
    if importlib.util.find_spec(m):
        print('  Found module:', m)
"""
        res = subprocess.run([c, "-c", code], capture_output=True, text=True)
        print(res.stdout)
