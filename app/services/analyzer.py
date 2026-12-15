from pathlib import Path
import ast, math
from collections import Counter, defaultdict, deque

SUPPORTED = {".py"}
IGNORED_DIRS = {".git", "venv", ".venv", "__pycache__", "node_modules", "dist", "build"}

def safe_files(root: Path):
    result = []
    for p in root.rglob("*"):
        if not p.is_file() or p.suffix not in SUPPORTED:
            continue
        if any(part in IGNORED_DIRS for part in p.parts):
            continue
        if len(result) >= 1500:
            break
        try:
            if p.stat().st_size <= 1_000_000:
                result.append(p)
        except OSError:
            pass
    return result

def analyze_repository(root: Path, project_id: str):
    files = safe_files(root)
    symbols, imports, tests = [], [], []
    parse_errors = []
    file_metrics = []
    module_by_path = {}
    for path in files:
        rel = path.relative_to(root).as_posix()
        module = rel[:-3].replace("/", ".")
        if module.endswith(".__init__"):
            module = module[:-9]
        module_by_path[rel] = module
        try:
            source = path.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(source)
        except (SyntaxError, ValueError) as e:
            parse_errors.append({"file": rel, "error": str(e)[:180]})
            continue
        functions = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
        import_names = []
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                import_names.extend(a.name for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module:
                import_names.append(n.module)
        imports.extend({"file": rel, "module": x} for x in sorted(set(import_names)))
        for n in functions:
            symbols.append({"name": n.name, "kind": "function", "file": rel,
                            "line": n.lineno, "end_line": getattr(n, "end_lineno", n.lineno)})
            if n.name.startswith("test_") or "test" in rel.lower():
                tests.append({"name": n.name, "file": rel, "line": n.lineno})
        for n in classes:
            symbols.append({"name": n.name, "kind": "class", "file": rel,
                            "line": n.lineno, "end_line": getattr(n, "end_lineno", n.lineno)})
        complexity = sum(1 for n in ast.walk(tree) if isinstance(n, (
            ast.If, ast.For, ast.AsyncFor, ast.While, ast.And, ast.Or,
            ast.ExceptHandler, ast.IfExp, ast.comprehension)))
        loc = len(source.splitlines())
        file_metrics.append({"file": rel, "loc": loc, "functions": len(functions),
                             "classes": len(classes), "complexity": complexity})
    # Approximate local file dependency graph from import paths.
    known = set(module_by_path.values())
    edges = []
    for item in imports:
        target = item["module"]
        candidates = [m for m in known if target == m or target.startswith(m + ".") or m.startswith(target + ".")]
        if candidates and target != module_by_path.get(item["file"]):
            edges.append({"source": item["file"], "target": sorted(candidates, key=len)[0].replace(".", "/") + ".py"})
    # Deduplicate graph edges.
    edges = [dict(t) for t in { (e["source"], e["target"]): e for e in edges }.values() if e["source"] != e["target"]]
    total_loc = sum(x["loc"] for x in file_metrics)
    total_complexity = sum(x["complexity"] for x in file_metrics)
    total_symbols = len(symbols)
    # Explainable baseline heuristic, not a trained ML prediction.
    risk_items = []
    for m in sorted(file_metrics, key=lambda x: (x["complexity"] + x["loc"] / 40), reverse=True)[:10]:
        score = min(100, round(m["complexity"] * 4 + m["loc"] * 0.35 + m["functions"] * 1.5))
        level = "High" if score >= 65 else "Medium" if score >= 35 else "Low"
        risk_items.append({**m, "risk_score": score, "risk_level": level,
                           "reasons": ["complexity", "file size", "function count"]})
    return {
        "project_id": project_id,
        "summary": {"files_scanned": len(files), "symbols_found": total_symbols,
                    "dependencies_found": len(edges), "tests_found": len(tests),
                    "total_loc": total_loc, "parse_errors": len(parse_errors),
                    "average_complexity_per_file": round(total_complexity / max(1, len(file_metrics)), 2)},
        "languages": [{"language": "Python", "files": len(files)}] if files else [],
        "symbols": symbols[:500], "dependencies": edges[:500],
        "risk_hotspots": risk_items, "tests": tests[:200],
        "parse_errors": parse_errors[:50],
        "limitations": [
            "This MVP analyzes Python files only.",
            "Dependency edges are inferred from local import statements; dynamic imports and runtime relationships may be missed.",
            "Risk scores are explainable heuristic indicators, not a trained defect-prediction model.",
            "Test recommendations are based on discovered test functions, not proven coverage or execution results."
        ]
    }
