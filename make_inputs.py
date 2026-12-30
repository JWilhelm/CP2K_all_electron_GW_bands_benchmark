"""make_inputs.py: all-electron inputs with single Gaussians, the exponents of a published contracted basis set.
Usage: make_inputs.py <data folder> <folder of the old inputs> <output folder> <basis tag> <crystal> ..."""
import re, sys, os
data, old, out, tag = sys.argv[1:5]
FILES = {"def2-TZVP": ("EMSL_BASIS_SETS", "Ahlrichs-def2-TZVP"), "aug-DZVP": ("BASIS_AUG_MOLOPT_ae", "aug-DZVP-MOLOPT-ae"), "aug-TZVP": ("BASIS_AUG_MOLOPT_ae", "aug-TZVP-MOLOPT-ae")}
PATH = """        NPOINTS 12
        SPECIAL_POINT L 0.5 0.5 0.5
        SPECIAL_POINT GAMMA 0 0 0
        SPECIAL_POINT X 0.5 0.0 0.5
        SPECIAL_POINT W 0.5 0.25 0.75
        SPECIAL_POINT K 0.375 0.375 0.75
        SPECIAL_POINT GAMMA 0 0 0
"""

def smallest_exponent(s):
    """1.3/d^2, d = distance of nearest neighbours (bohr): smaller exponents make the overlap matrix singular"""
    a = 2 * float(re.search(r"\n\s+A 0\.0 (\S+)", s)[1]) / 0.529177
    return 1.3 / (a * (3**.5 / 4 if re.search(r"0\.25 0\.25 0\.25", s) else .5))**2

def exponents(element, floor):
    """exponents per l of the basis set, each once; exponents below floor are replaced by floor, unless the next one is closer than a factor 1.5"""
    name = FILES[tag][1]; lines = open(f"{data}/{FILES[tag][0]}").read().splitlines()
    i = next(i for i, l in enumerate(lines) if l.split()[:1] == [element] and name in l.split()[1:]) + 1
    text = [l.split("#")[0].split() for l in lines[i:i + 400]]; text = [l for l in text if l]
    n_set = int(text[0][0]); p = 1; result = {}
    for _ in range(n_set):
        n, lmin, lmax, nexp = map(int, text[p][:4]); shells = list(map(int, text[p][4:])); p += 1
        rows = [[float(x) for x in l] for l in text[p:p + nexp]]; p += nexp; c = 1
        for l, m in zip(range(lmin, lmax + 1), shells):
            for r in rows:
                if any(abs(x) > 0 for x in r[c:c + m]): result.setdefault(l, set()).add(r[0])
            c += m
    for l, e in result.items():
        kept = {a for a in e if a >= floor}
        result[l] = kept | ({floor} if len(kept) < len(e) and min(kept) > 1.5 * floor else set())
    return {l: sorted(e, reverse=True) for l, e in result.items()}

def basis_section(element, floor):
    e = exponents(element, floor); block = [f"        {sum(map(len, e.values()))}"]
    for l in sorted(e):
        for a in e[l]: block += [f"        {l + 1} {l} {l} 1 1", f"        {a:.10f} 1.0"]
    return "      &BASIS ORB\n" + "\n".join(block) + "\n      &END BASIS\n"

for crystal in sys.argv[5:]:
    s = open(f"{old}/{crystal}/all_electron_after/gw.inp").read()
    floor = smallest_exponent(s)
    s = re.sub(r"(&KIND (\w+)\n.*?)      &BASIS ORB\n.*?      &END BASIS\n", lambda m: m[1] + basis_section(m[2], floor), s, flags=re.S)
    s = re.sub(r"(&BANDSTRUCTURE_PATH\n).*?(      &END BANDSTRUCTURE_PATH)", lambda m: m[1] + PATH + m[2], s, flags=re.S)
    s = s.replace("NUM_TIME_FREQ_POINTS 12", "NUM_TIME_FREQ_POINTS 24")
    s = re.sub(r"ALPHA [0-9.]+", "ALPHA 0.2", s); s = re.sub(r"BETA [0-9.]+", "BETA 0.5", s)
    if "GMIX_P" not in s: s = s.replace("        METHOD BROYDEN_MIXING", "        GMIX_P T\n        METHOD BROYDEN_MIXING")
    d = f"{out}/{crystal}/{tag}"; os.makedirs(d, exist_ok=True); open(d + "/gw.inp", "w").write(s)
    for x in sorted(set(re.findall(r"&KIND (\w+)", s))): print(crystal, tag, x, {l: (len(e), min(e)) for l, e in exponents(x, floor).items()})
