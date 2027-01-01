"""Initialize, inventory, export and check an NL2Hardware authoring dossier. No solver calls."""
import argparse
import csv
import ctypes.util
import importlib.util
import hashlib
import json
import platform
from urllib.parse import urlsplit
import realism
import shutil
import sys
from pathlib import Path

TOOLS = "python3 docker podman kicad-cli ngspice Xyce gmsh ccx FreeCADCmd renode qemu-system-arm arm-none-eabi-gcc clang omc simpleFoam foamRun ElmerSolver".split()
CHECKS = "requirements offline_rebuild parts reference mutations coupling alternative numerics boundaries isolation execution blind".split()
MCU = "boot sensor_io peripheral_output closed_loop disconnect reset".split()
FILES = "public/design.md verifier/adapt public/instruction.md public/submission.schema.json public/catalog.json public/smoke environment/lock.json verifier/evaluate verifier/scenarios.json calibration/reference/build calibration/alternative/build reports/stack.md reports/fidelity.md reports/progress.md evidence/sources.csv".split()
MANIFEST_CASES = {
    "reference": "ACCEPT", "alternative": "ACCEPT",
    "missing": "REJECT_MISSING", "invalid": "REJECT_SCHEMA",
    "manifest_only": "REJECT_MISMATCH", "engineering_only": "REJECT_MISMATCH",
}
ADAPTER_CASES = {
    "equivalent": "PASS", "template_only": "DESIGN_FAIL",
    "cad_fault": "DESIGN_FAIL", "pcb_fault": "DESIGN_FAIL",
    "integration_fault": "DESIGN_FAIL",
}
REPLAYS = {"boundaries":"replay", "numerics":"invalid_run"}
TIMING_REGRESSIONS = ("window", "prefix", "interval")
# These are normalized verdicts of the check under test, not whole-device scores.
INVALID = ("INFRA_ERROR", "INCONCLUSIVE")
REJECTED = INVALID + ("UNTESTED",)
CONTROL_CASES = {
    "scenario": {"unknown": ("INFRA_ERROR",), "bad_config": ("INFRA_ERROR",)},
    "stimulus": {"absent": INVALID, "empty": INVALID, "wrong_condition": INVALID},
    "trigger": {"early": INVALID, "late": INVALID},
    "band": {"lower": ("PASS", "DESIGN_FAIL"), "upper": ("PASS", "DESIGN_FAIL"),
             "below": ("DESIGN_FAIL",), "above": ("DESIGN_FAIL",)},
    "direction": {"opposite_request": ("PASS",), "wrong_sign": ("DESIGN_FAIL",)},
    "coverage": {"missing_condition": ("INFRA_ERROR",), "reused_run": REJECTED},
    "aggregation": {"incomplete": REJECTED, "preview": REJECTED},
    "precision": {"boundary": ("PASS", "DESIGN_FAIL"), "outside": ("DESIGN_FAIL",)},
    "timebase": {"edge": ("PASS", "DESIGN_FAIL"), "late": ("DESIGN_FAIL",)},
    "causality": {"intervention": ("PASS", "DESIGN_FAIL")},
    "numerics": {"invalid_solution": INVALID},
    "environment": {"unavailable": ("INFRA_ERROR",)},
}
REGRESSIONS = TIMING_REGRESSIONS + tuple(CONTROL_CASES)
OPTIONAL = TIMING_REGRESSIONS + ("timebase", "numerics", "precision", "trigger", "band", "direction")

def regression_template(name):
    record = dict(status="pending", note="", log="")
    if name in CONTROL_CASES:
        record["cases"] = {case: dict(expected="", observed="", observation="")
                           for case in ("baseline", *CONTROL_CASES[name])}
    if name == "band":
        for edge in ("lower", "upper"):
            record["cases"][edge]["inclusive"] = None
    return record

def audit_regression(name, rec, require, filled):
    status = rec.get("status")
    if status == "na":
        require(name in OPTIONAL, name+" requires verification")
        return
    if not require(status == "pass", name+" regression unverified"):
        return
    if name not in CONTROL_CASES:
        return
    cases = rec.get("cases")
    if not require(isinstance(cases,dict), name+" missing cases"):
        return
    required = {"baseline": ("PASS",), **CONTROL_CASES[name]}
    for key in required:
        require(key in cases, name+" missing case: "+key)
    for key, case in cases.items():
        label = name+"."+key
        if not require(isinstance(case,dict), label+" invalid record"):
            continue
        filled(case,"expected observed observation",label)
        expected = case.get("expected")
        if name == "band" and key in ("lower", "upper"):
            closed = case.get("inclusive")
            if require(type(closed) is bool, label+" requires boolean inclusive"):
                require(expected == ("PASS" if closed else "DESIGN_FAIL"),
                        label+" expected outcome contradicts inclusive")
        require(expected in required.get(key, ("PASS","DESIGN_FAIL", *REJECTED)),
                label+" invalid expected outcome")
        require(case.get("observed")==expected, label+" unexpected observed outcome")


PUBLIC_EVIDENCE = ("decisions", "environment", "tool_test", "parity", "shortcut")

def public_inventory(root):
    """Snapshot the public tree only. Inspect archives and runtime mounts separately."""
    base = root / "public"
    if base.is_symlink() or not base.is_dir():
        raise ValueError("expected real public directory")
    files = {}
    def visit(folder):
        for path in sorted(folder.iterdir()):
            rel = path.relative_to(base).as_posix()
            if path.is_symlink():
                raise ValueError("public symlink: " + rel)
            if path.is_dir():
                visit(path)
            elif path.is_file():
                h = hashlib.sha256()
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        h.update(chunk)
                files[rel] = dict(sha256=h.hexdigest(), execute_bits=path.stat().st_mode & 0o111)
            else:
                raise ValueError("unsupported public entry: " + rel)
    visit(base)
    if not files:
        raise ValueError("empty public directory")
    digest = hashlib.sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode())
    return dict(sha256=digest.hexdigest(), files=files)


def verification_template():
    return dict(
        disclosure=dict(status="pending", reviewed_sha256="", **dict.fromkeys(PUBLIC_EVIDENCE, "")),
        freedom={domain: dict(choices="", limits="", valid="", invalid="")
                 for domain in ("cad","pcb")},
        holdout=dict(freeze="", difference="", binding="", result="", adapted=False),
        regressions={key:regression_template(key) for key in REGRESSIONS})

FIELDS = "source_id title edition locator access license".split()

def save(path, value):
    temp = path.with_suffix(path.suffix + ".new")
    with temp.open("x", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    temp.replace(path)

def read(path):
    def reject(value):
        raise ValueError("nonfinite number: " + value)
    def unique(pairs):
        data = {}
        for key, value in pairs:
            if key in data:
                raise ValueError(f"{path}: duplicate JSON key {key!r}")
            data[key] = value
        return data
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=reject,
                      object_pairs_hook=unique)

def init(root, product):
    if not product.strip():
        raise ValueError("missing product")
    root.mkdir(parents=True, exist_ok=False)
    for name in "public/library public/examples/valid public/examples/invalid environment verifier calibration/reference calibration/alternative calibration/mutations evidence reports logs".split():
        (root / name).mkdir(parents=True, exist_ok=True)
    with (root / "evidence/sources.csv").open("x", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow(FIELDS)
    (root / "reports/progress.md").write_text("# " + product + "\n\n待解析输入资料。\n", encoding="utf-8")
    checks = {k: dict(status="pending", log="") for k in CHECKS}
    for check, field in REPLAYS.items():
        checks[check][field] = ""
    mcu = dict(level="unknown", target="", note="", responsibilities="",
               driver_scope="unknown", driver_links=[],
               proof={"transaction":"", "driver_build":"", "driver_equivalent":""})
    save(root / "task.json", dict(product=product, mcu=mcu,
         appearance=dict(mode="pending", photos=[]),
         requirements=[], parts=[], tests=[], mutations=[], links=[], rebuilds=[], checks=checks))
    designs = {k: dict(status="pending", cad_source="", pcb_source="", binding="", result="")
               for k in ("reference", "alternative")}
    trials = {k: dict(status="pending", log="", observation="") for k in ADAPTER_CASES}
    save(root / "reports/adapter.json", dict(
        library_test="", cad_difference="", pcb_difference="", designs=designs, trials=trials))
    save(root / "reports/verification.json", verification_template())
    for design in ("product", "reference", "alternative"):
        save(root / f"reports/realism-{design}.json", realism.template())
    print(root / "task.json")

def rows(d, key):
    data = d[key]
    if not isinstance(data, list):
        raise ValueError(key + " must be a list")
    result = {}
    for item in data:
        identifier = item["id"]
        if not isinstance(identifier,str) or not identifier.strip() or identifier in result:
            raise ValueError(key + " missing or repeated id")
        result[identifier] = item
    return result

def catalog(d):
    result = []
    for key, item in rows(d,"parts").items():
        if item.get("verified_for_release") is not True:
            raise ValueError("unreviewed part, check sources, model and license: " + key)
        if not isinstance(item["datasheet"],dict) or not item["datasheet"]:
            raise ValueError("missing datasheet " + key)
        result.append(dict(id=key, name=item["name"], kind=item["kind"], datasheet=item["datasheet"]))
    if not result:
        raise ValueError("empty parts")
    return result

def appearance_issues(root, d, offline=False):
    """Check the declared photo index only. Do not fetch URLs or infer authenticity."""
    item = d.get("appearance")
    if not isinstance(item, dict) or item.get("mode") not in ("A", "B", "C"):
        return ["appearance: declare A/B/C before review"]
    photos = item.get("photos")
    if not isinstance(photos, list):
        return ["appearance: photos must be a list"]
    if item["mode"] != "B":
        return ["appearance: references require mode B"] if photos else []
    if not photos:
        return ["appearance: missing real product photo"]
    errors = []
    for i, photo in enumerate(photos):
        label = f"appearance.photos[{i}]: "
        if not isinstance(photo, dict) or photo.get("kind") != "product_photo":
            errors.append(label + "only real product photos allowed")
            continue
        for field in ("model", "locator", "verification", "rights"):
            if not isinstance(photo.get(field), str) or not photo[field].strip():
                errors.append(label + "missing " + field)
        url = photo.get("source")
        try:
            parsed = urlsplit(url) if isinstance(url, str) else None
            valid = parsed and parsed.scheme in ("http", "https") and parsed.hostname
        except ValueError:
            valid = False
        if not valid:
            errors.append(label + "missing original source URL")
        rel = photo.get("file")
        if not offline and not rel and photo.get("rights") == "link_only":
            continue
        if photo.get("rights") != "redistributable" or not str(photo.get("license") or "").strip():
            errors.append(label + "missing redistribution evidence")
        if not isinstance(rel, str) or not rel or Path(rel).anchor:
            errors.append(label + "missing local photo")
            continue
        path = (root / rel).resolve()
        if ((root / "public") not in path.parents or not path.is_file() or not path.stat().st_size
                or path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".avif", ".tif", ".tiff"}):
            errors.append(label + "invalid public photograph file")
    return errors


def audit(root,d):
    issues = appearance_issues(root, d, offline=True)
    def require(good, reason):
        if not good:
            issues.append(reason)
        return bool(good)
    def evidence(rel, label):
        if not isinstance(rel,str) or not rel.strip() or Path(rel).is_absolute():
            return require(False, label + " missing relative file")
        p = (root / rel).resolve()
        return require(root in p.parents and p.is_file() and p.stat().st_size > 0, label + " missing or outside: " + rel)
    def filled(item, fields, key):
        for field in fields.split():
            value=item.get(field)
            require(isinstance(value,str) and value.strip(), key+" missing "+field)
    filled(d,"product","task")
    for rel in FILES:
        if evidence(rel, "deliverable") and rel.endswith(".json"):
            require(read(root / rel), "empty " + rel)
    # Audit the authoring process, never hard-code a product's interface fields.
    instruction = "public/instruction.md"
    if root in (root / instruction).resolve().parents and (root / instruction).is_file():
        require("submission_manifest.json" in (root / instruction).read_text(encoding="utf-8"),
                "instruction must require submission_manifest.json")
    examples = {}
    for kind in ("valid", "invalid"):
        rel = "public/examples/" + kind + "/submission_manifest.json"
        if evidence(rel, "manifest example"):
            examples[kind] = read(root / rel)
    if len(examples) == 2:
        require(json.dumps(examples["valid"],sort_keys=True) != json.dumps(examples["invalid"],sort_keys=True),
                "manifest examples are identical")
    report = "reports/manifest.json"
    if evidence(report, "manifest regression"):
        tests = read(root / report)
        if require(isinstance(tests, dict), "manifest regression must be an object"):
            for name, expected in MANIFEST_CASES.items():
                case = tests.get(name)
                if require(isinstance(case, dict), "missing manifest regression: " + name):
                    require(case.get("result") == expected, "unexpected manifest result: " + name)
                    evidence(case.get("log"), "manifest " + name)
    # Different bytes are necessary evidence here, not proof of engineering diversity.
    for entry in ("verifier/adapt", "verifier/evaluate"):
        path = root / entry
        if path.is_file() and root in path.resolve().parents:
            require(path.stat().st_mode & 0o111, entry+" must be executable")
    adapter = {}
    if evidence("reports/adapter.json", "adapter regression"):
        adapter = read(root / "reports/adapter.json")
        if not isinstance(adapter, dict):
            raise ValueError("adapter regression must be an object")
        filled(adapter, "cad_difference pcb_difference", "adapter")
        evidence(adapter.get("library_test"), "offline library test")
        seen = {}
        for name in ("reference", "alternative"):
            case = adapter.get("designs", {}).get(name)
            if not require(isinstance(case,dict), "missing adapter design: "+name):
                continue
            require(case.get("status")=="PASS", "adapter design not passed: "+name)
            for key in ("cad_source", "pcb_source", "binding", "result"):
                rel = case.get(key)
                if not evidence(rel, name+" "+key):
                    continue
                path = (root / rel).resolve()
                if key.endswith("_source"):
                    digest = hashlib.sha256()
                    with path.open("rb") as stream:
                        for chunk in iter(lambda: stream.read(1048576), b""):
                            digest.update(chunk)
                    value = digest.hexdigest()
                else:
                    value = path
                    data = read(path)
                    require(isinstance(data, dict) and data, name+" invalid "+key)
                    if key=="result" and isinstance(data, dict):
                        require(data.get("status")=="PASS", name+" result must be PASS")
                require(seen.get(key)!=value, "designs share identical "+key)
                seen[key] = value
        for name, expected in ADAPTER_CASES.items():
            case = adapter.get("trials", {}).get(name)
            if require(isinstance(case,dict), "missing adapter trial: "+name):
                require(case.get("status")==expected, "unexpected adapter trial: "+name)
                filled(case,"observation",name)
                evidence(case.get("log"),"adapter "+name)
    report = "reports/verification.json"
    if evidence(report, "design space and judge regressions"):
        data = read(root / report)
        if not isinstance(data,dict):
            raise ValueError("verification must be an object")
        def item(group, name):
            group_data=data.get(group) if group else data
            value=group_data.get(name) if isinstance(group_data,dict) else None
            if require(isinstance(value,dict), "missing verification record: "+name):
                return value
            return {}
        review = item(None, "disclosure")
        require(review.get("status") == "pass", "public disclosure review pending or failed")
        for key in PUBLIC_EVIDENCE:
            evidence(review.get(key), "disclosure." + key)
        inventory = "reports/public-files.json"
        if evidence(inventory, "public inventory"):
            try:
                current = public_inventory(root)
                require(read(root / inventory) == current, "public inventory differs from public tree")
                require(review.get("reviewed_sha256") == current["sha256"],
                        "public files changed or review digest absent")
            except (OSError, ValueError, RuntimeError) as error:
                require(False, "public inventory: " + str(error))
        for domain in ("cad","pcb"):
            rec=item("freedom",domain)
            filled(rec,"choices limits",domain)
            for phase in ("valid","invalid"):
                evidence(rec.get(phase),domain+" "+phase)
        held=item(None,"holdout")
        filled(held,"difference","holdout")
        require(held.get("adapted") is True,"unverified holdout adaptation")
        for k in ("freeze","binding","result"):
            rel=held.get(k)
            if evidence(rel,"holdout "+k) and k!="freeze":
                f=(root / rel).resolve()
                value=read(f)
                require(isinstance(value,dict) and value,"empty holdout "+k)
                if k=="result" and isinstance(value,dict):
                    require(value.get("status") in ("PASS","DESIGN_FAIL"),
                            "holdout performance undetermined")
                if isinstance(adapter.get("designs"),dict):
                    for name in ("reference","alternative"):
                        original=adapter.get("designs",{}).get(name)
                        source=original.get(k) if isinstance(original,dict) else None
                        if isinstance(source,str):
                            require(f!=(root / source).resolve(),"holdout reuses "+name+" "+k)
        for name in REGRESSIONS:
            rec=item("regressions",name)
            filled(rec,"note",name)
            audit_regression(name, rec, require, filled)
            evidence(rec.get("log"),name+" regression or applicability")
    src=set()
    source_file=root / "evidence/sources.csv"
    if source_file.is_file() and root in source_file.resolve().parents:
        with source_file.open(encoding="utf-8-sig",newline="") as f:
            for entry in csv.DictReader(f):
                filled(entry," ".join(FIELDS),"sources")
                name=entry["source_id"]
                require(name not in src,"duplicate source "+str(name))
                src.add(name)
    require(src,"empty source index")
    m=d["mcu"]
    level=m["level"]
    for design in ("reference", "alternative"):
        issues.extend(realism.check(root, d, design, read))
    filled(m,"note","mcu")
    if level=="target":
        filled(m,"target responsibilities","mcu")
        require(m.get("driver_scope") == "solver", "MCU driver_scope must be solver for full design")
        for key in ("transaction", "driver_build", "driver_equivalent"):
            evidence(m.get("proof", {}).get(key), "MCU "+key)
        for k in MCU:
            evidence(m.get("proof", {}).get(k),"MCU "+k)
    if level=="na":
        evidence(m["proof"].get("na"),"MCU applicability")
    req,parts,tests,mut,links=(rows(d,k) for k in ("requirements","parts","tests","mutations","links"))
    if level == "target":
        refs = m.get("driver_links")
        if require(isinstance(refs, list) and refs, "MCU driver_links must be a nonempty list"):
            for ref in refs:
                require(isinstance(ref, str) and ref in links and links[ref].get("verified") is True,
                        "MCU driver link missing or unverified: "+str(ref))
    for label,items in (("requirements",req),("parts",parts),("tests",tests),("mutations",mut),("links",links)):
        require(items,"empty "+label)
    if parts and root in (root/"public/catalog.json").resolve().parents and (root/"public/catalog.json").is_file():
        try:
            exported=catalog(d)
        except (ValueError,KeyError) as error:
            issues.append(str(error))
        else:
            require(read(root/"public/catalog.json")==exported,"public catalog differs from allowlist")
    for key,a in parts.items():
        filled(a,"name kind source",key)
        require(a.get("source") in src,key+" unresolved source")
        for f in ("model","validation"):
            evidence(a.get(f),key+" "+f)
    passed=set()
    for key,t in tests.items():
        filled(t,"requirement scenario measurement assertion",key)
        require(t.get("requirement") in req,key+" orphan test")
        if evidence(t.get("log"),key) and t.get("status")=="PASS":
            passed.add(t["requirement"])
        else:
            issues.append(key+" baseline not verified")
    killed=set()
    for key,x in mut.items():
        filled(x,"fault expected observed",key)
        test=x.get("test")
        ok=require(test in tests,key+" orphan mutation")
        logged=evidence(x.get("log"),key)
        marked=require(x.get("detected") is True and x.get("expected") and x.get("observed")==x.get("expected"),key+" not detected as expected")
        if ok and logged and marked and tests[test].get("status")=="PASS":
            killed.add(tests[test]["requirement"])
    for key,x in links.items():
        filled(x,"path change effect",key)
        for f in ("baseline","intervention","restored"):
            evidence(x.get(f),key+" "+f)
        require(x.get("verified") is True,key+" unverified link")
    required=set()
    supported=set()
    for key,r in req.items():
        filled(r,"text source origin coverage",key)
        require(r.get("source") in src,key+" unresolved source")
        require(r.get("origin") in ("standard","product","benchmark"),key+" origin")
        require(type(r.get("required")) is bool,key+" required must be bool")
        coverage=r.get("coverage")
        require(coverage in ("direct","validated_approx","screen","physical_only","na","pending"),key+" coverage")
        if coverage!="direct":
            filled(r,"note",key)
        if coverage=="validated_approx":
            evidence(r.get("calibration"),key+" calibration")
        if coverage in ("direct","validated_approx"):
            supported.add(key)
            require(key in passed,key+" lacks passing test")
        if r.get("required") is True:
            required.add(key)
            require(key in supported and key in passed,key+" required coverage gap")
            require(key in killed,key+" missing detected fault")
    require(required,"no mandatory requirement")
    rebuilds=d["rebuilds"]
    require(isinstance(rebuilds,list) and len(set(rebuilds))>=2,"need two distinct cold rebuild logs")
    for rel in rebuilds:
        evidence(rel,"cold rebuild")
    for k in CHECKS:
        c=d["checks"][k]
        require(c["status"]=="pass",k+" pending or failed")
        evidence(c.get("log"),k)
        if k in REPLAYS:
            evidence(c.get(REPLAYS[k]),k+" "+REPLAYS[k])
    result=dict(status="INCOMPLETE" if issues else "REVIEW_REQUIRED", mcu=level,
                driver_scope="na" if level=="na" else m.get("driver_scope", "unknown"),
                requirements=len(req), mandatory=len(required), tested=len(supported & passed),
                gaps=sorted(required-(supported & passed)), issues=issues)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(bool(issues))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("init","probe","catalog","public-files","realism","audit"))
    parser.add_argument("directory",type=Path)
    parser.add_argument("--product",default="")
    args=parser.parse_args()
    root=args.directory.resolve()
    if args.action=="init":
        init(root,args.product)
        return 0
    if args.action == "public-files":
        print(json.dumps(public_inventory(root), ensure_ascii=False, indent=2))
        return 0
    d=read(root / "task.json")
    if args.action == "realism":
        issues = appearance_issues(root, d) + realism.check(root, d, "product", read)
        print(json.dumps(dict(status="INCOMPLETE" if issues else "REVIEW_REQUIRED",
                              issues=issues), ensure_ascii=False, indent=2))
        return int(bool(issues))
    if args.action=="probe":
        info=dict(platform=platform.platform(),python=platform.python_version(),paths={k:shutil.which(k) for k in TOOLS})
        info["libraries"]={k:ctypes.util.find_library(k) for k in ("ngspice","gmsh","mujoco")}
        info["modules"]={k:bool(importlib.util.find_spec(k)) for k in
                         ("cadquery","OCP","trimesh","coacd","gmsh","mujoco","pychrono","pydrake","PySpice","fmpy","numpy","scipy")}
        save(root / "reports/inventory.json",info)
        print(json.dumps(info,indent=2))
    elif args.action=="catalog":
        save(root / "public/catalog.json",catalog(d))
    else:
        return audit(root,d)
    return 0

if __name__=="__main__":
    try:
        sys.exit(main())
    except (ValueError,KeyError,OSError,AttributeError,TypeError,RuntimeError,csv.Error) as error:
        sys.exit("Task input error: "+str(error))
