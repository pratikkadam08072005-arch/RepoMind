from pathlib import Path
from app.services.analyzer import analyze_repository

def test_analyzer_finds_python_symbols(tmp_path: Path):
    (tmp_path / "example.py").write_text("def hello():\\n    return 'hi'\\n", encoding="utf-8")
    result = analyze_repository(tmp_path, "test123")
    assert result["summary"]["files_scanned"] == 1
    assert any(s["name"] == "hello" for s in result["symbols"])
