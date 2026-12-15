from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os, zipfile, shutil, uuid

from app.services.analyzer import analyze_repository

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "workspace"
DATA.mkdir(exist_ok=True)

app = FastAPI(title="RepoMind", version="0.1.0",
              description="Repository intelligence: code structure, dependencies, change-risk heuristics and test discovery.")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

class AnalyzeRequest(BaseModel):
    project_id: str

@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/health")
def health():
    return {"status": "healthy", "product": "RepoMind"}

@app.post("/api/repositories/upload")
async def upload_repository(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".zip"):
        raise HTTPException(400, "Upload a .zip archive.")
    project_id = uuid.uuid4().hex[:10]
    project_dir = DATA / project_id
    project_dir.mkdir()
    archive = project_dir / "upload.zip"
    content = await file.read()
    if len(content) > 50 * 1024 * 1024:
        shutil.rmtree(project_dir, ignore_errors=True)
        raise HTTPException(413, "ZIP must be 50 MB or smaller.")
    archive.write_bytes(content)
    try:
        with zipfile.ZipFile(archive) as zf:
            # Reject path traversal and only extract regular files.
            for info in zf.infolist():
                target = (project_dir / "source" / info.filename).resolve()
                if not str(target).startswith(str((project_dir / "source").resolve()) + os.sep):
                    raise HTTPException(400, "Unsafe archive path detected.")
            zf.extractall(project_dir / "source")
    except zipfile.BadZipFile:
        shutil.rmtree(project_dir, ignore_errors=True)
        raise HTTPException(400, "The uploaded file is not a valid ZIP archive.")
    archive.unlink(missing_ok=True)
    return {"project_id": project_id, "filename": file.filename,
            "message": "Repository uploaded. Click Analyze repository."}

@app.post("/api/repositories/analyze")
def analyze(req: AnalyzeRequest):
    source = DATA / req.project_id / "source"
    if not source.exists():
        raise HTTPException(404, "Repository not found. Upload it again.")
    try:
        return analyze_repository(source, req.project_id)
    except Exception as exc:
        raise HTTPException(500, f"Analysis failed: {type(exc).__name__}: {exc}")

@app.get("/api/repositories/{project_id}/files")
def files(project_id: str):
    source = DATA / project_id / "source"
    if not source.exists():
        raise HTTPException(404, "Repository not found.")
    return {"files": [p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()][:500]}
