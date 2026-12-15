# RepoMind — AI Software Engineering Intelligence (MVP)

RepoMind is a local-first repository analysis web application. Upload a ZIP of a Python project to inspect its structure, AST symbols, import-derived dependencies, discovered tests and explainable complexity/risk hotspots.

## What this version includes
- FastAPI backend and browser dashboard
- ZIP upload with size limit and basic path-traversal protection
- Python AST parsing (functions, classes, imports)
- Import-based local dependency graph
- Test-function discovery
- Explainable heuristic complexity/risk indicators
- Repository summary and JSON API

## Important scope notes
This is a working MVP foundation, not the full production platform described in the roadmap. It does **not** yet include GitHub OAuth, multi-language parsing, commit-to-commit change impact, a trained ML defect predictor, automated test execution, or an LLM assistant. The risk indicator is a heuristic and must not be presented as a validated ML prediction. The analyzer intentionally reads Python source only.

## Requirements
- Windows 10/11
- Python 3.10 or newer (3.12 recommended)
- PowerShell
- A ZIP archive of a Python project

## Run on Windows (PowerShell)
1. Extract `RepoMind.zip`.
2. Open PowerShell in the extracted `RepoMind` folder.
3. Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this for the current terminal only:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

4. Install dependencies:
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

5. Start the server:
```powershell
uvicorn app.main:app --reload
```

6. Open:
- App: http://127.0.0.1:8000
- Interactive API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/api/health

7. In the web app, choose a ZIP file of a Python project, click **Upload repository**, then **Analyze repository**.

## Try with the included sample
Create a ZIP containing the `sample_project` folder (or any Python project) and upload it.

## API
- `GET /api/health`
- `POST /api/repositories/upload` — multipart form field `file` (ZIP)
- `POST /api/repositories/analyze` — JSON `{"project_id":"..."}`
- `GET /api/repositories/{project_id}/files`

## Security and privacy
- Runs locally; uploaded code is stored in `workspace/` on your computer.
- Do not upload confidential company code without authorization.
- This is a learning MVP. Do not expose it publicly without adding authentication, authorization, stricter archive handling, resource limits and secure deployment configuration.
- Uploaded source is treated as untrusted input. Do not execute repository code.

## Project structure
```text
RepoMind/
├── app/
│   ├── main.py
│   └── services/analyzer.py
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── sample_project/
├── tests/
├── workspace/
├── requirements.txt
└── README.md
```

## Next development milestones
1. Persist users/repositories/analysis reports in PostgreSQL.
2. Add GitHub OAuth and commit/PR ingestion.
3. Add JavaScript/TypeScript/Java parsing with Tree-sitter.
4. Build symbol-level call/dependency graph.
5. Add commit diff impact analysis and test mapping.
6. Build a labeled historical dataset and evaluate an ML risk model.
7. Add CI, authentication, secure deployment and observability.
