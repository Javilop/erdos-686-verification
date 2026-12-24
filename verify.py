"""Fresh compilation and kernel replay of ZeHua Lu's answers to Erdős #686."""
import argparse
import concurrent.futures as cf
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import time

from inputs import ROOT, WORK, SRC, OBJ, ENTRY, inputs, source, check

MATH = "d13f23b723b8a846827a245b89c10fc7d3f11612"
LEAN = "5045d0056413266e57c625dcd7c365b10e377c52"
LOGS = WORK / "logs"
AUX = WORK / "questions"
STANDARD = {"propext", "Classical.choice", "Quot.sound"}
EQUALITIES = {"Review686.main_same", "Review686.square_same"}
EXPECTED = EQUALITIES | {
    "BlockATG.large_lengths", "BlockATG.forbidden_progression",
    "BlockATG.not_erdos_686", "BlockATG.not_erdos_686_square",
    "Review686.old_main_no", "Review686.old_square_no",
    "Review686.main_no", "Review686.square_no",
}


def output(args, cwd=ROOT):
    return sp.check_output(args, cwd=cwd, text=True, encoding="utf-8").strip()


def dependency(pkg, directory, existing):
    url, rev = pkg["url"].removesuffix(".git"), pkg["rev"]
    check(url.startswith("https://github.com/") and re.fullmatch("[0-9a-f]{40}", rev), pkg)
    if not existing and not (directory / ".git").exists():
        directory.mkdir(parents=True, exist_ok=True)
        for args in (["init", "-q"], ["remote", "add", "origin", url],
                     ["fetch", "-q", "--depth=1", "origin", rev], ["checkout", "-q", "--detach", rev]):
            sp.run(["git", *args], cwd=directory, check=True)
    check(output(["git", "rev-parse", "HEAD"], directory) == rev, str(directory))
    check(output(["git", "remote", "get-url", "origin"], directory).removesuffix(".git") == url,
          "Unexpected Git origin in " + str(directory))
    check(not output(["git", "status", "--porcelain", "--untracked-files=no"], directory),
          "Tracked changes in " + str(directory))
    print("Dependency", pkg["name"], rev, flush=True)
    return directory / ".lake/build/lib/lean"


def setup(packages, imports, existing):
    version = output(["lean", "--version"])
    print(version)
    check("version 4.34.1," in version and LEAN in version, "Incorrect Lean toolchain")
    os.environ.pop("LEAN_PATH", None)
    os.environ.update(LEAN_NUM_THREADS="1", MATHLIB_NO_CACHE_ON_UPDATE="1",
                      MATHLIB_CACHE_DIR=str(WORK / "cache"))
    math = existing or WORK / "mathlib"
    pins = {pkg["name"]: pkg for pkg in packages}
    check(len(pins) == 9 and pins["mathlib"]["rev"] == MATH, "Unexpected mathlib manifest")
    paths = [dependency(pins.pop("mathlib"), math, existing)]
    for name, pkg in sorted(pins.items()):
        paths.append(dependency(pkg, math / ".lake/packages" / name, existing))
    if not existing:
        sp.run(["lake", "exe", "cache", "get", *imports], cwd=math, check=True)
    for name in imports:
        check(any((p / source(name).with_suffix(".olean")).is_file() for p in paths),
              "Missing dependency " + name)
    os.environ["LEAN_PATH"] = os.pathsep.join(map(str, paths))


def compile_file(name, folder, objdir, source_file=None):
    rel = source_file or source(name)
    cmd = ["lean", "-j1"]
    if name.startswith("OAI."):
        cmd.append("-DautoImplicit=false")
    if objdir is not None:
        obj = objdir / source(name).with_suffix(".olean")
        obj.parent.mkdir(parents=True, exist_ok=True)
        cmd += ["-o", obj]
    proc = sp.run([*cmd, rel], cwd=folder, stdout=sp.PIPE, stderr=sp.STDOUT,
                  text=True, encoding="utf-8")
    (LOGS / f"{name}.log").write_text(proc.stdout, encoding="utf-8")
    if proc.returncode or (objdir is not None and not obj.is_file()):
        raise RuntimeError(f"Compilation failed in {name} (exit {proc.returncode})\n{proc.stdout}")
    check(not re.search(r"declaration uses ['`]sorry['`]", proc.stdout), "Proof gap in " + name)
    return proc.stdout


def preflight():
    AUX.mkdir(exist_ok=True)
    compile_file("Questions", ROOT, AUX)
    os.environ["LEAN_PATH"] = str(AUX) + os.pathsep + os.environ["LEAN_PATH"]
    shutil.copyfile(ROOT / "Controls.lean.in", AUX / "Controls.lean")
    result = sp.run(["lean", "-j1", "Controls.lean"], cwd=AUX, text=True, encoding="utf-8",
                    stdout=sp.PIPE, stderr=sp.STDOUT)
    (LOGS / "Controls.log").write_text(result.stdout, encoding="utf-8")
    errors = re.findall(r"^Controls\.lean:(\d+):\d+: error: (.+)$", result.stdout, re.M)
    check(result.returncode == 1 and errors == [("7", "Type mismatch"), ("11", "Type mismatch")]
          and result.stdout.count("error:") == 2, result.stdout)
    print("PASS both proposition equalities by rfl. Lean rejected both the positive answer and k >= 1 controls.",
          flush=True)


def build(deps, jobs):
    # This directory is reserved for a new build, never a downloaded object cache.
    check(not OBJ.exists() or not any(OBJ.iterdir()), f"Use an empty {OBJ} for a new compilation")
    OBJ.mkdir(exist_ok=True)
    os.environ["LEAN_PATH"] = str(OBJ) + os.pathsep + os.environ["LEAN_PATH"]
    rank = {name: 0 for name in deps}
    for name in reversed(deps):
        for dep in deps[name]:
            rank[dep] = max(rank[dep], rank[name] + 1)
    pending = set(deps)
    running = {}
    finished = set()
    start = time.monotonic()
    with cf.ThreadPoolExecutor(max_workers=jobs) as pool:
        while pending or running:
            ready = [n for n in pending if deps[n] <= finished]
            for name in sorted(ready, key=lambda n: (-rank[n], n))[:jobs - len(running)]:
                pending.remove(name)
                job = pool.submit(compile_file, name, SRC, OBJ)
                running[job] = name
            check(running, "No buildable module")
            for job in cf.wait(running, return_when=cf.FIRST_COMPLETED).done:
                name = running.pop(job)
                job.result()
                finished.add(name)
                print(f"{len(finished):3}/{len(deps)}  {time.monotonic()-start:6.1f}s  {name}", flush=True)
    check(finished == set(deps) and ENTRY in finished, "Incomplete build")
    print("PASS all 751 reachable modules compiled from source.", flush=True)


def audit(text):
    # Names are fixed independently of the Lean file and of output ordering.
    found = {}
    pattern = r"'([^']+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])"
    for name, body in re.findall(pattern, text):
        check(name not in found, "Repeated axiom report for " + name)
        found[name] = {a.strip() for a in body.split(",") if a.strip()}
    check(found.keys() == EXPECTED, f"Missing or unexpected reports: {found.keys() ^ EXPECTED}")
    for name, axioms in found.items():
        check(axioms <= STANDARD, f"{name} uses {axioms}")
    print("PASS 10 axiom reports, no unapproved axioms.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1, help="simultaneous lean -j1 processes")
    parser.add_argument("--mathlib", type=Path, help="use an existing clean, compiled pinned checkout")
    parser.add_argument("--preflight", action="store_true", help="stop before compiling the proof")
    parser.add_argument("--skip-fresh", action="store_true", help="stop after the axiom audit")
    args = parser.parse_args()
    check(args.jobs > 0, "Expected at least one worker")
    packages, deps, imports = inputs()
    LOGS.mkdir(exist_ok=True)
    setup(packages, imports, args.mathlib.resolve() if args.mathlib else None)
    preflight()
    if args.preflight:
        print("Preflight only. No proof has been checked.")
        return
    build(deps, args.jobs)
    compile_file("Review686", ROOT, OBJ)
    print("PASS all four refutations typecheck.", flush=True)
    report = compile_file("Audit", ROOT, None)
    print(report, flush=True)
    audit(report)
    if args.skip_fresh:
        print("Skipped fresh kernel replay.")
        return
    print("Running leanchecker --fresh -v Review686", flush=True)
    sp.run(["leanchecker", "--fresh", "-v", "Review686"], cwd=ROOT, check=True)
    print("PASS fresh kernel replay of Review686 and imports.", flush=True)


if __name__ == "__main__":
    main()
