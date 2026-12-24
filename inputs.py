"""Reconstruct the exact input graph from published, digest-pinned bytes."""
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp
import zipfile

ROOT = Path(__file__).parent.resolve()
WORK = ROOT / ".work"
SRC = WORK / "src"
OBJ = WORK / "obj"
ZIP = WORK / "lu.zip"
BASE = "Erdos686/BlockATG/"
ENTRY = "BlockATG.Erdos686"
ARCHIVE = "08c18b38691397a44900a85e86a6ff9fe95a80b991cb2c4877b7619e008d0150"
GRAPH = "0e57925a54e7644c92b0c428ff64817039f78017570865255142849ab893fd32"
FILE = "Erdos686-paper-and-Lean-revised.zip"
MIRROR = "https://raw.githubusercontent.com/ZEHUALU22/mathematics-research/e26e46022572b1e6081d1c3fcb0303a93d725470/number-theory/erdos-686"
FC = {
    "old": ("d4399c9755950c03b62b547218037120d8d73865",
            "edca997d47e3773a0b623d923582e2fb10ca61ecb42b7d330c7ae1650d72d9f6"),
    "new": ("5f2098d5aa4410777edbbc2d49b5b8671eec7835",
            "d57ee62190e546ffce06483cae33ec5ead14601375e0a6277c9e564362bcaba3"),
}
IMPORT = re.compile(r"^(?:(?:public|private|meta|all) +)*import +(?:all +)?(\S+)", re.M)


def check(test, why):
    if not test:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source(name):
    check(re.fullmatch(r"[a-zA-Z0-9_]+(?:\.[a-zA-Z0-9_]+)*", name), name)
    return Path(*name.split(".")).with_suffix(".lean")


def fetch(target, expected, *urls):
    if not target.exists():
        part = target.with_suffix(".tmp")
        for url in urls:
            print("Fetching", url, flush=True)
            result = sp.run(["curl", "-fsSL", "--retry", "2", "--max-time", "180",
                             "--proto", "=https", "-o", part, url])
            if not result.returncode and sha(part.read_bytes()) == expected:
                part.replace(target)
                break
    check(target.is_file() and sha(target.read_bytes()) == expected, f"Bad input: {target}")
    print("SHA256", expected, target.name)


def questions():
    text = (ROOT / "Questions.lean").read_text(encoding="utf-8")
    for tag, (rev, digest) in FC.items():
        path = WORK / f"{rev}.lean"
        url = f"https://raw.githubusercontent.com/google-deepmind/formal-conjectures/{rev}/FormalConjectures/ErdosProblems/686.lean"
        fetch(path, digest, url)
        original = path.read_text(encoding="utf-8")
        for suffix, kind in [("", "Main"), (".variants.square", "Square")]:
            start = f"theorem erdos_686{suffix} :\n"
            check(original.count(start) == 1, start)
            body = original.split(start)[1].split(" := by", 1)[0]
            key = f"abbrev {tag}{kind} : Prop :=\n"
            check(text.count(key) == 1 and text.split(key)[1].split("\n\n", 1)[0] == body,
                  f"Statement differs: {tag}{kind}")
    print("PASS 4/4 Formal Conjectures proposition bodies match exactly.")


def inputs():
    WORK.mkdir(exist_ok=True)
    fetch(ZIP, ARCHIVE, f"https://zenodo.org/api/records/25519038/files/{FILE}/content",
          f"https://zenodo.org/records/25519038/files/{FILE}?download=1", f"{MIRROR}/{FILE}")
    questions()
    deps, tags, external = {}, {}, set(IMPORT.findall((ROOT / "Questions.lean").read_text(encoding="utf-8")))
    with zipfile.ZipFile(ZIP) as z:
        for folder in ("Erdos686/", BASE):
            for line in z.read(folder + "SHA256SUMS").decode().splitlines():
                digest, path = line.split("  ", 1)
                check(sha(z.read(folder + path)) == digest, path)
        packages = json.loads(z.read(BASE + "upstream/uniform/lake-manifest.json"))["packages"]
        manifest = json.loads(z.read(BASE + "sources.json"))
        check(len(manifest) == 754, "Unexpected source list")
        for path, digest in manifest.items():
            check(sha(z.read(BASE + "src/" + path)) == digest, path)
        local = {name[:-5].replace("/", ".") for name in manifest}
        visiting = set()

        def visit(name):
            if name in tags:
                return
            check(name not in visiting, "Import cycle")
            visiting.add(name)
            rel = source(name)
            data = z.read(BASE + "src/" + rel.as_posix())
            output = SRC / rel
            output.parent.mkdir(exist_ok=True, parents=True)
            if output.exists():
                check(output.read_bytes() == data, f"Changed source: {name}")
            else:
                output.write_bytes(data)
            imports = set(IMPORT.findall(data.decode()))
            external.update(imports - local)
            digest = hashlib.sha256(data)
            for imported in sorted(imports & local):
                visit(imported)
                digest.update(imported.encode())
                digest.update(tags[imported].encode())
            deps[name] = imports & local
            tags[name] = digest.hexdigest()
            visiting.remove(name)

        visit(ENTRY)
    check(len(deps) == 751 and tags[ENTRY] == GRAPH, "Unexpected import graph")
    check(all(i.startswith(("Mathlib.", "Batteries.", "Lean.")) for i in external), "Unknown import")
    print("PASS 754 source hashes, both SHA256SUMS files, 751 reachable modules.", GRAPH, flush=True)
    return packages, deps, sorted(i for i in external if not i.startswith("Lean."))


if __name__ == "__main__":
    inputs()
