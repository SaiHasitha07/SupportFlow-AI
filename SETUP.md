# Run SupportFlow-AI locally

Use two terminal tabs. The first runs the Python API and the second runs the React dashboard. Keep both open while testing. Use fictional messages because the demo has no authentication and may save feature requests locally.

## 1. Get the project and tools

On [GitHub](https://github.com/SaiHasitha07/SupportFlow-AI), select **Code → Download ZIP** and extract it. In VS Code, choose **File → Open Folder** and select the folder containing both `backend` and `frontend`. This is the project root.

Install [Python 3.12](https://www.python.org/downloads/), [Node.js 24 with npm](https://nodejs.org/en/download) and [Ollama](https://ollama.com/download). Restart VS Code after installation. Open **Terminal → New Terminal**.

### Windows PowerShell

```powershell
py -3.12 --version
node --version
npm.cmd --version
ollama --version
```

### macOS or Linux

```bash
python3.12 --version
node --version
npm --version
ollama --version
```

Expect Python 3.12 and Node 24. The Windows commands use the virtual environment's Python directly, so you can leave PowerShell execution policies unchanged.

## 2. Prepare the classifier

Open the Ollama app. If the service is not running, use `ollama serve` in a separate terminal and leave it running. In the project terminal, run

```sh
ollama pull phi3:mini
ollama list
```

Check that the model list includes `phi3:mini`. The API calls Ollama at `http://127.0.0.1:11434/api/chat`. To use a different installed local model, set `OLLAMA_MODEL` in the backend terminal before starting Python.

The first knowledge search separately downloads `sentence-transformers/all-MiniLM-L6-v2`. Keep internet access available for the initial installations and model downloads. No paid API key is required.

## 3. Start the backend in terminal 1

Start in the project root. Choose the commands for your system.

### Windows PowerShell

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### macOS or Linux

```bash
cd backend
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload
```

Open [API health](http://127.0.0.1:8000/health). Before the first search, expect

```json
{"status":"ok","index_loaded":false}
```

The API builds the search index on demand. This health check only confirms the API is responding and reports the index state.

## 4. Start the dashboard in terminal 2

Click **+** in the VS Code terminal panel. Check that the new terminal starts in the project root.

### Windows PowerShell

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

### macOS or Linux

```bash
cd frontend
npm install
npm run dev
```

Open [SupportFlow-AI](http://localhost:5173). Vite forwards `/api/chat` to the backend at `http://127.0.0.1:8000/chat`. Use the Vite address to load the dashboard.

## 5. Verify the application

1. Enter **I need a human agent.** Click **Draft reply**. Look for **Human review needed**. This flags the inquiry without opening a ticket.
2. Check **Classifier** in the analysis panel. **Ollama** indicates a valid model response. **Fallback rules** means the app used keyword matching. Check the Ollama service and model name if that was unexpected.
3. Select **Account access** or enter **How do I reset my password?** and click **Draft reply**. The first search may take longer while the model downloads. Look for the Password Reset article and a similarity score. Refresh the health endpoint to check whether the index loaded.
4. To isolate the API from the dashboard, open [Swagger UI](http://127.0.0.1:8000/docs), expand **POST /chat**, choose **Try it out**, paste the following JSON and click **Execute**.

```json
{"query":"I need a human agent."}
```

Expect HTTP 200 and `"escalate": true`. An empty or whitespace-only query should return HTTP 422.

## 6. Run checks

Use a fresh terminal at the project root after completing installation. The backend tests simulate model outputs and embeddings. They can run with Ollama stopped.

### Windows PowerShell

```powershell
cd backend
.\.venv\Scripts\python.exe -m pip install "httpx>=0.28,<1"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
cd ../frontend
npm.cmd run build
```

### macOS or Linux

```bash
cd backend
.venv/bin/python -m pip install "httpx>=0.28,<1"
.venv/bin/python -m unittest discover -s tests -v
cd ../frontend
npm run build
```

The current suite contains 15 tests. Look for **OK** and a generated `frontend/dist` folder. A JavaScript chunk-size warning can appear on a successful build.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Python cannot import app.main | Run Uvicorn from the backend folder using the virtual environment's Python. |
| Port 5173 is occupied | Stop the earlier Vite instance with Ctrl+C. The frontend uses a fixed port. |
| Dashboard reports no reply | Check API health and terminal 1. The frontend times out after 90 seconds. If a model is still downloading, wait for it to finish before retrying a sample question. |
| Fallback rules appear | Run `ollama list` and confirm the model name. Test it with `ollama run phi3:mini "Say hello"`. A timeout or invalid model output also triggers fallback. |
| Search unavailable | Check connectivity for the initial MiniLM download and confirm `backend/data/knowledge_base.json` exists. Restart the API after editing the articles. |
| A feature request remains after clearing the session | Clear session affects browser history only. The local log is `backend/data/feature_requests.log`. Redaction is partial. Keep logs private. |

## Stop and restart

Press **Ctrl+C** in each server terminal to stop it. On later runs, start Ollama, repeat only the Uvicorn command from `backend`, then run the development command from `frontend`. Repeat dependency installation if the dependency files change.
