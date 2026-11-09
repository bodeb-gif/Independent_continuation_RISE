"""Check the exported Yale ZIP in isolation and deliver the verified artifacts."""
from pathlib import Path
import hashlib, io, json, re, shutil, subprocess, zipfile
import pymupdf

W = Path(__file__).resolve().parent
ROOT = W.parents[3]
P = ROOT / "Sol_paper/yale_stem"
Z = W / "Bode_Bosell_Yale_STEM_Overleaf_2026-11-08.zip"
TEX = "/Library/TeX/texbin/pdflatex"

def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        while chunk := f.read(8 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()

def pdf_text(p):
    with pymupdf.open(p) as d:
        return "\n".join(page.get_text() for page in d)

def compile_pdf(cwd, stem, runs):
    for i in range(runs):
        r = subprocess.run(
            [TEX, "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", stem + ".tex"],
            cwd=cwd, capture_output=True, text=True,
        )
        (W / f"independent-{cwd.name}-{stem}-{i+1}.log").write_text(r.stdout + r.stderr)
        assert r.returncode == 0, (cwd, stem, "compile failed")
    log = (cwd / (stem + ".log")).read_text()
    assert not any(s in log for s in ["LaTeX Warning", "Overfull", "undefined"]), (cwd, stem, "warnings")
    return cwd / (stem + ".pdf")

with zipfile.ZipFile(Z) as z:
    assert z.testzip() is None
    assert all(not Path(n).is_absolute() and ".." not in Path(n).parts for n in z.namelist())
    assert not any("private" in n.lower() or "reviewer_statement" in n.lower() for n in z.namelist())
    z.extractall(W / "standalone")
S = W / "standalone"
assert pdf_text(compile_pdf(S, "main", 3)) == pdf_text(P / "manuscript.pdf")
assert pdf_text(compile_pdf(S, "OnlineResource1", 2)) == pdf_text(P / "OnlineResource1.pdf")

with zipfile.ZipFile(S / "OnlineResource2.zip") as z:
    assert z.testzip() is None
    z.extractall(W / "replication_standalone")
assert pdf_text(compile_pdf(W / "replication_standalone", "OnlineResource1", 2)) == pdf_text(P / "OnlineResource1.pdf")

allowed = {
    "OnlineResource1.tex", "provenance_note.tex", "provenance_note.pdf",
    "supplementary/provenance_note.pdf", "README.txt", "README.md",
}
with zipfile.ZipFile(ROOT / "Sol_paper/OnlineResource2.zip") as a, zipfile.ZipFile(P / "OnlineResource2.zip") as b:
    assert set(a.namelist()) == set(b.namelist())
    changed = {n for n in a.namelist() if a.read(n) != b.read(n)}
    assert changed == allowed, changed
    numeric_files = [n for n in a.namelist() if n.endswith((".csv", ".json", ".py"))]
    assert all(a.read(n) == b.read(n) for n in numeric_files)
assert sha(ROOT / "Sol_paper/OnlineResource3.zip") == sha(P / "OnlineResource3.zip")

private_contacts = ["diegomardian10@gmail.com", "vzwang33@gmail.com", "jeremy26@bu.edu"]
scanned = 0
def scan(data, name):
    global scanned
    scanned += 1
    if name.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for n in z.namelist():
                scan(z.read(n), n)
        return
    if name.endswith(".pdf"):
        with pymupdf.open(stream=data, filetype="pdf") as d:
            text = "\n".join(p.get_text() for p in d) + str(d.metadata)
    else:
        text = data.decode("utf-8", errors="ignore")
    assert not any(contact.lower() in text.lower() for contact in private_contacts), name
    if name.endswith(".pdf"):
        assert "\ufffd" not in text, name
scan(Z.read_bytes(), Z.name)

frozen = json.loads((ROOT / "data/scored/proquest/sol_paper_concision_20261108/frozen_evidence_hashes.json").read_text())
assert all(sha(ROOT / name) == digest for name, digest in frozen.items())
receipt = json.loads((W / "build_receipt.json").read_text())
assert all(sha(ROOT / "Sol_paper" / name) == digest for name, digest in receipt["source_hashes"].items())

downloads = Path("/Users/bodebosell/Downloads")
original_downloads = {
    "Bode_Econ_Manuscript_2026-11-08.pdf": "6776e5da49788bbf7f92911170a781500f0e7d807f34fb2078142feef61d6deb",
    "Bode_Econ_Overleaf_2026-11-08.zip": "efebe4d8b2682c2b2ec7c1f14fa6a259166ceccc164d1dbdfc8dcb51cce03573",
}
assert all(sha(downloads / name) == digest for name, digest in original_downloads.items())
deliveries = {
    Z.name: Z,
    "Bode_Bosell_Yale_STEM_Research_Paper_2026-11-08.pdf": P / "manuscript.pdf",
    "Bode_Bosell_Yale_STEM_Supplement_2026-11-08.pdf": P / "OnlineResource1.pdf",
}
for name, source in deliveries.items():
    shutil.copy2(source, downloads / name)
    assert sha(source) == sha(downloads / name)

receipt.update(
    independent_main_compile_matches=True,
    independent_supplement_compile_matches=True,
    independent_replication_supplement_compile_matches=True,
    numerical_and_code_files_unchanged=len(numeric_files),
    original_data_and_evidence_files_unchanged=len(frozen),
    recursively_checked_archive_entries=scanned,
    original_downloads_unchanged=True,
    outputs={str(downloads / n): sha(downloads / n) for n in deliveries},
)
(W / "delivery_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps({k: v for k, v in receipt.items() if k != "source_hashes"}, indent=2))
