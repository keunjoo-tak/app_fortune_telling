# app_fortune_telling

FastAPI backend service for Fortune Studio.
It receives user input, calls Vertex AI Gemini, and returns structured fortune analysis.

## English

### 1) Project Structure
```text
app_fortune_telling/
|- api/
|- clients/
|- core/
|- services/fortune/
|- utils/
|- data/
|- tests/
|- main.py
\- requirements.txt
```

### 2) Local Run (Windows)
```powershell
cd D:\dev\app_fortune_telling
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

cd D:\dev
D:\dev\app_fortune_telling\.venv\Scripts\python.exe -m uvicorn app_fortune_telling.main:app --app-dir D:\dev --host 127.0.0.1 --port 5000
```

### 3) Environment Variables
Recommended `app_fortune_telling/.env`:
```env
APP_NAME=fortune_telling
API_PREFIX=/api/v1
HOST=0.0.0.0
PORT=5000
CORS_ORIGINS=http://127.0.0.1:5173,http://localhost:5173

GCP_PROJECT_ID=fortune-telling-487407
GCP_LOCATION=us-central1
GEMINI_MODEL_NAME=gemini-2.5-pro
GOOGLE_APPLICATION_CREDENTIALS=D:\dev\fortune-telling-487407-b4b5f26e9df0.json

LOG_DIR=/data/logs
STORE_JSONL=true
```

Required:
- `GCP_PROJECT_ID`
- `GOOGLE_APPLICATION_CREDENTIALS`

### 4) API Endpoints
- `GET /api/v1/health`
- `POST /api/v1/fortune/run`

### 5) Test
```powershell
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5000/api/v1/health | Select-Object -ExpandProperty Content
```

```powershell
$body = @{
  name_kr = "Hong Gil Dong"
  name_hanja = "HongGilDong"
  birth_date = "1995-10-20"
  calendar_type = "solar"
  is_leap_month = $false
  birth_time_range = "14:00-14:30"
  question_type = "career"
  tone_strength = 50
  user_question = "I want to know my job change luck this year."
} | ConvertTo-Json

Invoke-WebRequest -UseBasicParsing -Method POST `
  -Uri http://127.0.0.1:5000/api/v1/fortune/run `
  -ContentType "application/json" `
  -Body $body | Select-Object -ExpandProperty Content
```

### 6) Deployment
Cloud Run deployment scripts are under:
- `D:\dev\deploy\gcp`

---

## 한국어

### 1) 프로젝트 구조
- FastAPI 기반 백엔드이며 운세 입력을 받아 Gemini 호출 후 구조화된 결과를 반환합니다.

### 2) 로컬 실행
```powershell
cd D:\dev\app_fortune_telling
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

cd D:\dev
D:\dev\app_fortune_telling\.venv\Scripts\python.exe -m uvicorn app_fortune_telling.main:app --app-dir D:\dev --host 127.0.0.1 --port 5000
```

### 3) 주요 환경변수
- `GCP_PROJECT_ID`
- `GOOGLE_APPLICATION_CREDENTIALS`
- `GEMINI_MODEL_NAME`
- `CORS_ORIGINS`

### 4) API
- `GET /api/v1/health`
- `POST /api/v1/fortune/run`

### 5) 테스트
- 헬스체크: `http://127.0.0.1:5000/api/v1/health`
- 운세요청: `POST /api/v1/fortune/run`

### 6) 배포
- Cloud Run 배포 스크립트: `D:\dev\deploy\gcp`
