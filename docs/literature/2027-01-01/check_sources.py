"""Check the R457/R460 catalogue, loop example and public sources.

Run with python3 -ISB check_sources.py [--release]. Standard library only.
The optional network checks parse text and bytes. They never execute the
downloaded files, install software, build Lean or run a numerical certificate.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import re
import tarfile
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
OPENAI = "a2bbc6fd79ca59f967fa6599169d1e688ca75185"
RELEASE = "04d6f97e4a3092e2ab0f210a319eb97b551068ee"
REBUILT = "ad53419de079eb8f95f60313473374624a348546"
DATA = "83451ddb400ab4fa43494dfa4ab9b722d8b0a8d6"
SOURCE_DIGEST = "975a6c1bd0b6abffe03e61fcf6b7a999b6915c1561ba88f05d2eb14ae652e142"
MANIFEST_DIGEST = "3f7a335b84b6c7631742cacc5343dfcd11cf72f5221ff79b2b9268790b4b22c5"
PAPERS = {
    "2612.24492v1": "e08514d4f2cd7b74c6cd92c8ebf2053b9945e982907cda7266a5ff4f765b7513",
    "2612.48905v1": "016aa018e23a88de080923855bf7f03e44cd6d8977ab13b549b69a497200c448",
    "2612.44243v1": "c76b7b92889fa3e1455ec87eec985c0aad1fa4d213e6d017b17022c7e96eba63",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return sha256(data).hexdigest()


def catalogue():
    with (HERE / "papers.csv").open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
    expected = {"arXiv new": 1881, "arXiv revision": 328, "Crossref": 855,
                "Hexagon": 44, "Hexagon addition": 10, "Release": 9,
                "Journal addition": 13, "Earlier context": 3}
    require(Counter(r["source"] for r in rows) == expected, "source counts")
    require(len({r["url"] for r in rows}) == len(rows), "duplicate links")
    require(Counter(r["source_read"] for r in rows) ==
            {"Index only": 2984, "Manuscript": 131, "Article or manuscript": 7,
             "Abstract": 17, "Status only": 4}, "reading depth counts")
    require(sum(r["date"] >= "2026-09" for r in rows) == 1341, "September onward")
    for r in rows:
        require(r["url"].startswith("https://") and r["title"], r["identifier"])
        require(r["date"] and r["date"] <= "2027-01-01", "record date")
        require(bool(r["cited_in"]) == (r["source_read"] != "Index only"), "reading status")
        require((r["notice"] == "Withdrawal" and bool(r["cited_in"])) ==
                (r["source_read"] == "Status only"), "withdrawal cited for content")
        require(all(not v.lstrip().startswith(("=", "+", "-", "@")) for v in r.values()),
                "possible spreadsheet formula in " + r["identifier"])
    require(Counter(r["notice"] for r in rows if r["notice"]) ==
            {"Correction": 6, "Withdrawal": 19, "PDF says v2": 1}, "notices")
    require(sum(bool(r["cited_in"]) for r in rows) == 159, "citation count")
    for part, n in (("BREAKDOWN", 46), ("WATER", 47), ("LOOPS", 4), ("SURVEY", 70)):
        article = (HERE / (part + ".md")).read_text(encoding="utf-8").casefold()
        total = 0
        for r in rows:
            via_doi = (not r["source"].startswith("arXiv") and
                       r["doi"] and r["doi"].casefold() in article)
            cited = r["url"].casefold() in article or bool(via_doi)
            require(cited == (part in r["cited_in"]), part + " " + r["identifier"])
            total += cited
        require(total == n, part)
    page = (HERE / "index.html").read_text(encoding="utf-8")
    payload = page.split('<script id="records" type="application/json">', 1)[1].split("</script>", 1)[0]
    require(json.loads(payload) == [reader.fieldnames] + [list(r.values()) for r in rows],
            "the offline reader and CSV differ")
    print("Catalogue and reader agree on all 3,143 records and 159 chapter-linked records.")


def profile():
    """Check the plotted derivative and independently integrate its signed lobes."""
    def cutoff(radius):
        if radius <= 0.5:
            return 1.0
        if radius >= 1:
            return 0.0
        t = 2 * radius - 1
        a, b = math.exp(-1 / (1 - t)), math.exp(-1 / t)
        return a / (a + b)

    def velocity(radius):
        if not 0.5 < radius < 1:
            return cutoff(radius)
        t = 2 * radius - 1
        q = cutoff(radius)
        return q - 2 * radius * q * (1 - q) * (t**-2 + (1 - t)**-2)

    path = ET.parse(HERE / "loop-profile.svg").find(".//*[@id='profile-line']")
    data = path.attrib["d"]
    require(data in (HERE / "index.html").read_text(encoding="utf-8"), "embedded profile")
    points = data.removeprefix("M").split()
    require(len(points) == 401, "profile points")
    for i, point in enumerate(points, -200):
        x, y = map(float, point.split(","))
        r = i / 200
        require(abs(x - (366 + 224*r)) < 0.0051 and
                abs(y - (131 - 51*velocity(abs(r)))) < 0.0051, "profile ordinate")
    for width in (0.25, 0.5, 0.65, 0.75, 0.85, 1.0, 1.2):
        n = 32768
        mean = math.fsum(velocity((i+0.5)*width/n) for i in range(n)) / n
        require(abs(mean - cutoff(width)) < 5e-9, "profile average")
    print("Checked 401 plotted points and seven window averages in the loop illustration.")


def fetch(url, limit=24_000_000, region=None):
    headers = {"Accept-Encoding": "identity", "User-Agent": "VortexLab/2027-source-check"}
    if region is not None:
        start, end = region
        headers["Range"] = f"bytes={start}-{end}"
        limit = end - start + 1
    with urlopen(Request(url, headers=headers), timeout=45) as response:
        if region is not None:
            require(response.status == 206 and response.headers.get("Content-Range", "")
                    .startswith(f"bytes {start}-{end}/"), "server did not honor the byte range")
        result = response.read(limit + 1)
        require(len(result) <= limit and (region is None or len(result) == limit), "response length")
        return result


def compact(s):
    return " ".join(s.split())


def decls(text):
    """Text comparison for the formatting of these pinned files only."""
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    text = re.sub(r"--[^\n]*", "", text).replace("∇⬝", "divergence")
    pattern = r"^(def|abbrev|structure|instance) (\S+)[^\n]*(?:\n(?:[ \t].*|(?=\n)))*"
    result = {}
    for match in re.finditer(pattern, text, re.M):
        name = "metric instance" if match[1] == "instance" else match[2]
        require(name not in result, "ambiguous name " + name)
        result[name] = compact(match[0])
    return result


def statements():
    cache = {}

    def source(path):
        if path not in cache:
            require(re.fullmatch(r"[\w./-]+", path) and ".." not in path, "path")
            cache[path] = fetch(f"https://raw.githubusercontent.com/openai/math/{OPENAI}/lean/{path}").decode()
        return cache[path]

    scope = source("docs/388.md")
    manifest = source("formalization.yaml")
    links = re.findall(r"\[([\w]+\.lean)\]\(\.\./ComparatorChallenges/[\w.]+#L(\d+)-L(\d+)\)", scope)
    require(len(links) == 12, "target count")
    names = set()
    for file, lo, hi in links:
        path = "ComparatorChallenges/" + file
        lines = source(path).splitlines()[int(lo)-1:int(hi)]
        a = compact("\n".join(lines).split(":= by", 1)[0])
        name = re.match(r"theorem (\w+)", a)[1]
        cfg_path = path[:-5] + ".json"
        cfg = json.loads(source(cfg_path))
        full, = [n for n in cfg["theorem_names"] if n.split(".")[-1] == name]
        names.add(full)
        pattern = (r"comparator_config: " + re.escape(cfg_path) +
                   r"\s+declaration: " + re.escape(full) + r"\s+file: (\S+)")
        dest = re.search(pattern, manifest)[1]
        module = cfg["solution_module"].replace(".", "/") + ".lean"
        if dest != module:
            require("public import " + dest[:-5].replace("/", ".") in source(module), dest)
        sol = source(dest)
        start = re.search(r"(?m)^theorem " + re.escape(name) + r"\b", sol).start()
        b = compact(sol[start:sol.index(":= by", start)])
        require(a == b, name)
    require(len(names) == 12, "duplicate target")
    ns = "OAI/MathematicalPhysics/NavierStokes/"
    mill = source("ComparatorChallenges/NavierStokes.lean")
    require('local notation "∇⬝" => divergence' in mill, "divergence notation")
    stable = source("ComparatorChallenges/NavierStokesStableBlowup.lean")
    sob, flow = stable.split("namespace OAI.MathematicalPhysics.NavierStokes.WholeSpace", 1)
    checks = [
        (mill, 11, [ns + p + ".lean" for p in
                    ("Millennium/Formulation", "Millennium/PeriodicFormulation", "Millennium")]),
        (sob, 6, ["OAI/Analysis/Fourier/RealSobolev/Definition.lean"]),
        (flow, 29, [ns + "WholeSpace/Formulation.lean"]),
    ]
    for challenge, count, files in checks:
        wanted = decls(challenge)
        got = {k: v for f in files for k, v in decls(source(f)).items()}
        require(len(wanted) == count, "definition count")
        for key, val in wanted.items():
            require(val == got.get(key), key)
    print("Matched 12 theorem headers and 46 selected declarations as text.")


def archives():
    trees = []
    for rev in (RELEASE, REBUILT):
        raw = fetch("https://codeload.github.com/tristanbuckmaster/navier-stokes/tar.gz/" + rev)
        tree, hashes = {}, []
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:
            for member in tar:
                if not member.isfile():
                    continue
                name = member.name.split("/", 1)[1]
                if name.startswith("lean/"):
                    require(name not in tree, "duplicate path")
                    tree[name] = digest(tar.extractfile(member).read())
                if name.startswith("certificate/nsorbit/") and name.endswith((".cu", ".cuh", ".py")):
                    hashes.append(digest(tar.extractfile(member).read()))
                if name == "README.md" and rev == RELEASE:
                    note = tar.extractfile(member).read().decode()
                    require(SOURCE_DIGEST in note and MANIFEST_DIGEST in note, "authors' digests")
        if rev == RELEASE:
            require(len(hashes) == 153, "certificate source count")
            require(digest("".join(h + "\n" for h in sorted(hashes)).encode()) ==
                    SOURCE_DIGEST, "certificate source hash")
        trees.append(tree)
    require(len(trees[0]) == 2282 and trees[0] == trees[1], "Lean trees")
    print("Matched 2,282 Lean-tree files and the digest of 153 program sources.")


def certificate_index():
    repo = "tristanbuckmaster/navier-stokes-certificate"
    base = f"https://huggingface.co/datasets/{repo}/resolve/{DATA}/"
    listing = json.loads(fetch(f"https://huggingface.co/api/datasets/{repo}/tree/{DATA}"))
    meta = {e["path"]: e for e in listing}
    names = set()
    for line in fetch(base + "SHA256SUMS.parts").decode().splitlines():
        h, name = line.split()
        require(meta[name]["lfs"]["oid"] == h, "part metadata")
        names.add(name)
    require(names == {f"alpha1.tar.part0{i}" for i in range(7)}, "archive parts")
    require(sum(meta[n]["size"] for n in names) == 1_362_896_250_880, "reported length")
    # Ranges are specific to this archive. A server returning a full part is rejected.
    data = fetch(base + "alpha1.tar.part00", region=(512, 7_596_361))
    require(digest(data) == MANIFEST_DIGEST, "input manifest")
    manifest = {}
    for line in data.decode().splitlines():
        h, name = line.split("  ", 1)
        require(name not in manifest and re.fullmatch("[0-9a-f]{64}", h), "manifest entry")
        manifest[name] = h
    require(len(manifest) == 80_670, "data file count")
    require(sum(k.startswith("count/ports/") for k in manifest) == 75_799, "ports")
    require(sum(k.startswith("count/holds/") for k in manifest) == 1_334, "holds")
    for part, start, length, name in (
        ("00", 7_596_544, 196_608, "count/block_options.json"),
        ("06", 192_894_940_160, 1_310_720, "orbit/parameters.json"),
    ):
        buf = fetch(base + "alpha1.tar.part" + part, region=(start, start + length - 1))
        header = ("alpha1/" + name).encode() + b"\0"
        off, = [i for i in range(0, len(buf), 512) if buf.startswith(header, i)]
        item = tarfile.TarInfo.frombuf(buf[off:off+512], "utf-8", "strict")
        require(digest(buf[off+512:off+512+item.size]) == manifest[name], name)
    print("Matched seven part identifiers, the 80,670-entry manifest and two JSON payloads.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true",
                        help="also fetch the pinned public sources and small archive ranges")
    parser.add_argument("--control", action="store_true",
                        help="also compare the three December control PDFs with the review copies")
    args = parser.parse_args()
    catalogue()
    profile()
    if args.control:
        sources = (HERE / "SOURCES.md").read_text(encoding="utf-8")
        for paper, expected in PAPERS.items():
            require(expected in sources and digest(fetch("https://arxiv.org/pdf/" + paper))
                    == expected, "PDF bytes differ for " + paper)
        print("Matched all three control PDF digests. This compares files only.")
    if args.release:
        statements()
        archives()
        certificate_index()
        print("Source identity checks only. No proof or numerical certificate was replayed.")
