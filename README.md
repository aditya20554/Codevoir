# CodeVoir — AI Mock Interview Platform

CodeVoir is an AI-powered mock interview platform that simulates real technical interviews with voice interaction, a live code editor, and intelligent adaptive questioning. It runs three interview rounds — DSA (Data Structures & Algorithms), CS Fundamentals, and Project/Behavioral — evaluating candidates in real time and generating detailed feedback reports.

---

## Features

- **Voice-first interviewing** — Real-time speech recognition via Web Speech API with ElevenLabs TTS for a natural AI interviewer voice. Falls back to browser speech synthesis if no ElevenLabs key is set.
- **Live code editor** — Monaco Editor with syntax highlighting and multi-language support: Python, JavaScript, Java, C, and C++. Submissions run against test cases in a subprocess sandbox.
- **18-node LangGraph pipeline** — Intent resolution, signal extraction, evaluation, contradiction detection, difficulty adjustment, phase tracking, memory compression, and adaptive response generation.
- **Intelligent adaptive questioning** — Tracks 7 interview phases (reading → clarification → brute_force → optimization → coding → testing → closing) and dynamically decides what to probe next.
- **Behavioral signal analysis** — Tracks speech patterns (WPM, fillers, hesitations), editor behavior (keystrokes, rewrites, approach switches), silence profiles, and confidence trends.
- **Static code analysis** — Tree-sitter AST traversal for loop depth, recursion detection, boundary checks, and dead code detection — zero LLM cost.
- **Contradiction detection** — Catches when a candidate's current claims conflict with prior statements.
- **Adaptive difficulty & pressure** — Adjusts question difficulty and interviewer pressure based on candidate performance.
- **Company-specific interviewer personalities** — Interviewer style adapts per target company (Google, Meta, Amazon, etc.).
- **Resume parsing** — Upload PDF resumes for context-aware project/behavioral questions.
- **Detailed feedback reports** — Per-question scoring across problem-solving, coding, communication, debugging, and DSA knowledge — with radar charts, timeline analysis, and hire/reject recommendations.
- **Learning agent** — RAG-powered study assistant that ingests custom sources (URLs, PDFs, GitHub repos) and answers questions with citations.
- **Job opportunity crawler** — Scrapes Unstop and Devfolio on a 7-hour cycle and matches listings against your resume.
- **Dashboard** — Interview history, XP/leveling, and company card tracking.
- **Session persistence** — SQLite with WAL mode. All data auto-saves on first run; no database setup required.
- **Google OAuth** — Optional login. The app runs fully in guest mode without it.

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend framework** | React 19, Vite 8 |
| **Styling** | Tailwind CSS 3.4, Framer Motion 12 |
| **State management** | Zustand 5 |
| **Routing** | React Router 7 |
| **Code editor** | Monaco Editor 0.55 (same engine as VS Code) |
| **3D visualization** | Three.js 0.184, React Three Fiber 9, React Three Drei 10 |
| **Real-time transport** | Socket.io 4 |
| **HTTP client** | Axios 1 |
| **Speech recognition** | Web Speech API (browser-native, Chrome/Edge only) |
| **Text-to-speech** | ElevenLabs API (optional), Web Speech API (fallback) |
| **Backend framework** | FastAPI 0.136, Uvicorn 0.47 |
| **Data validation** | Pydantic v2 |
| **AI orchestration** | LangGraph 1.2, LangChain 1.3 |
| **LLM provider** | OpenAI GPT-4o / GPT-4o-mini via LiteLLM |
| **Code analysis** | Tree-sitter 0.22 (Python, JavaScript, Java, C, C++ grammars) |
| **Resume parsing** | PDFMiner, PDFPlumber |
| **Authentication** | Google OAuth 2.0, JWT (python-jose) |
| **Database** | SQLite with WAL mode (auto-created, no setup needed) |
| **C/C++ compilation** | GCC / G++ (w64devkit on Windows, Xcode CLT on macOS, build-essential on Linux) |
| **Java compilation** | JDK 11+ (OpenJDK) |
| **Python runtime** | Python 3.11+ |
| **Node.js runtime** | Node.js 18+ |

---

## Prerequisites

### Required

| Tool | Minimum version | Where to get it |
|---|---|---|
| Python | 3.11 | https://www.python.org/downloads/ |
| Node.js | 18 | https://nodejs.org/en/download |
| OpenAI API key | — | https://platform.openai.com/api-keys |

### Optional

| Tool | Purpose | Where to get it |
|---|---|---|
| GCC / G++ | Compile and run C and C++ submissions | See [C/C++ Compiler Setup](#cc-compiler-setup) |
| JDK 11+ | Compile and run Java submissions | See [Java Setup](#java-setup) |
| ElevenLabs API key | Natural AI voice (browser TTS used without it) | https://elevenlabs.io |
| Google OAuth credentials | Login + persistent interview history | https://console.cloud.google.com |

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-org/CodeVoir.git
cd CodeVoir
```

### 2. Backend setup

```bash
cd backend

# Create and activate a Python virtual environment
python -m venv venv

# Activate — choose for your OS:
venv\Scripts\activate          # Windows (PowerShell / CMD)
source venv/bin/activate       # macOS / Linux

# Install Python dependencies
pip install -r requirements.txt

# Create your .env from the template
cp .env.example .env           # macOS / Linux
copy .env.example .env         # Windows
```

Open `backend/.env` in a text editor and fill in your values:

```dotenv
# ── LLM (required) ─────────────────────────────────────────────
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini

# ── Auth (optional — skip to run as guest) ─────────────────────
OAUTH_CLIENT_ID=
OAUTH_CLIENT_SECRET=
APP_AUTH_SECRET=any-random-string-here
FRONTEND_URL=http://127.0.0.1:5176

# ── Interview tuning (safe to leave as defaults) ───────────────
MAX_CONTEXT_MESSAGES=20
MAX_INTERVIEW_DURATION_MINUTES=60
MEMORY_SUMMARY_TRIGGER=15
CONTRADICTION_CONFIDENCE_THRESHOLD=0.7
```

Start the backend:

```bash
uvicorn main:app --reload --port 8000
```

You should see `Application startup complete`. SQLite databases (`sessions.db`, `opportunities.db`) are created automatically in `backend/data/` on first run.

### 3. Frontend setup

Open a **second terminal**:

```bash
cd frontend
npm install
```

Create the frontend environment file:

```bash
# macOS / Linux
touch .env.local

# Windows PowerShell
New-Item .env.local -ItemType File
```

Add the following to `frontend/.env.local`:

```dotenv
VITE_API_URL=http://127.0.0.1:8000

# Optional: ElevenLabs TTS (browser Web Speech API used if blank)
VITE_ELEVENLABS_API_KEY=
VITE_ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM
```

Start the frontend:

```bash
npm run dev
```

### 4. Open the app

Navigate to **http://127.0.0.1:5176** in **Chrome or Edge** (required — Web Speech API microphone does not work in Firefox or Safari).

---

## C/C++ Compiler Setup

The Monaco editor can compile and run C/C++ submissions if `gcc`/`g++` are on your PATH. Python and JavaScript work without this.

### Windows

**Option A — w64devkit (recommended, no PATH changes needed)**

Run once from the project root:

```powershell
.\scripts\setup-w64devkit.ps1
```

**Option B — MSYS2 (manual)**

1. Download from https://www.msys2.org/ and install
2. Open the MSYS2 terminal:

```bash
pacman -Syu
pacman -S mingw-w64-x86_64-gcc
```

3. Add `C:\msys64\mingw64\bin` to your Windows system PATH:
   - Open Start → search **"Edit environment variables"**
   - Under System variables → select **Path** → **Edit** → **New**
   - Add `C:\msys64\mingw64\bin` → click OK
   - Restart your terminal

**Option C — Visual Studio Build Tools**

Download from https://visualstudio.microsoft.com/visual-cpp-build-tools/ and install the **"Desktop development with C++"** workload. This installs MSVC (`cl.exe`), not GCC — the runner uses GCC, so pair this with MSYS2 if you want `gcc`/`g++`.

### macOS

```bash
xcode-select --install
```

Click **Install** in the dialog that appears. This installs `gcc` and `g++` via Xcode Command Line Tools.

### Linux (Ubuntu / Debian)

```bash
sudo apt update && sudo apt install build-essential
```

### Linux (Fedora / RHEL)

```bash
sudo dnf groupinstall "Development Tools"
```

### Linux (Arch)

```bash
sudo pacman -S base-devel
```

### Verify (all platforms)

```bash
gcc --version
g++ --version
```

Both should print version info. If they do not, the compiler is not on PATH.

---

## Java Setup

### Windows

1. Download OpenJDK 17 from https://adoptium.net/
2. Run the installer — check **"Set JAVA_HOME"** and **"Add to PATH"** during install
3. Restart your terminal

### macOS

```bash
brew install openjdk@17
sudo ln -sfn /opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk /Library/Java/JavaVirtualMachines/openjdk-17.jdk
```

### Linux (Ubuntu / Debian)

```bash
sudo apt install default-jdk
```

### Verify (all platforms)

```bash
java --version
javac --version
```

---

## Environment Variables Reference

### `backend/.env`

| Variable | Required | Default | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | **Yes** | — | Your OpenAI API key |
| `OPENAI_MODEL` | No | `gpt-4o-mini` | OpenAI model to use (e.g. `gpt-4o`) |
| `OAUTH_CLIENT_ID` | No | — | Google OAuth client ID — enables login and dashboard history |
| `OAUTH_CLIENT_SECRET` | No | — | Google OAuth client secret |
| `APP_AUTH_SECRET` | No | dev default | Secret used to sign JWTs — set to a random string in any shared environment |
| `FRONTEND_URL` | No | `http://127.0.0.1:5176` | Allowed CORS origin |
| `MAX_CONTEXT_MESSAGES` | No | `20` | Max messages kept in LLM context per turn |
| `MAX_INTERVIEW_DURATION_MINUTES` | No | `60` | Hard cap on interview session length |
| `MEMORY_SUMMARY_TRIGGER` | No | `15` | Message count before memory compression runs |
| `CONTRADICTION_CONFIDENCE_THRESHOLD` | No | `0.7` | Minimum confidence score to surface a contradiction |

### `frontend/.env.local`

| Variable | Required | Default | Description |
|---|---|---|---|
| `VITE_API_URL` | **Yes** | — | Backend URL — must be `http://127.0.0.1:8000` for local dev |
| `VITE_ELEVENLABS_API_KEY` | No | — | ElevenLabs key for natural TTS voice |
| `VITE_ELEVENLABS_VOICE_ID` | No | `21m00Tcm4TlvDq8ikWAM` | ElevenLabs voice ID (Rachel is the default) |

---

## Google OAuth Setup (optional)

Without OAuth the app runs fully in guest mode — all interview rounds work, but history and the dashboard are not persisted across sessions.

To enable login:

1. Go to https://console.cloud.google.com → **APIs & Services** → **Credentials**
2. Create an **OAuth 2.0 Client ID** (Web application type)
3. Under **Authorized redirect URIs** add: `http://127.0.0.1:8000/api/auth/callback`
4. Copy the Client ID and Client Secret into `backend/.env`:

```dotenv
OAUTH_CLIENT_ID=your-client-id.apps.googleusercontent.com
OAUTH_CLIENT_SECRET=your-client-secret
```

---

## Ports & URLs

| Service | URL | Notes |
|---|---|---|
| Frontend | http://127.0.0.1:5176 | Use Chrome or Edge for microphone support |
| Backend API | http://127.0.0.1:8000 | FastAPI server |
| Swagger / API docs | http://127.0.0.1:8000/docs | Interactive API explorer |
| OAuth redirect | http://127.0.0.1:8000/api/auth/callback | Must match your Google Console setting |

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `OPENAI_API_KEY not set` or LLM errors | Add your key to `backend/.env` and restart uvicorn |
| Frontend shows API errors or blank screen | Confirm `VITE_API_URL=http://127.0.0.1:8000` in `frontend/.env.local` and that the backend is running |
| Microphone not working | Use Chrome or Edge — Firefox and Safari do not support Web Speech API |
| C++ / C won't compile — "compiler not found" | Follow [C/C++ Compiler Setup](#cc-compiler-setup) for your OS |
| Java won't compile — "javac not found" | Follow [Java Setup](#java-setup) for your OS |
| OAuth login fails or redirect error | Check that `http://127.0.0.1:8000/api/auth/callback` is listed in your Google OAuth redirect URIs |
| Port 8000 already in use | Run `uvicorn main:app --port 9000` and update `VITE_API_URL` in `frontend/.env.local` |
| Port 5176 already in use | Edit `frontend/vite.config.js` and change the `port` value |
| `pip install` fails | Ensure your virtual environment is activated (`venv\Scripts\activate` on Windows) |
| `npm install` fails | Delete `frontend/node_modules` and `frontend/package-lock.json`, then re-run `npm install` |
| SQLite error on startup | Delete `backend/data/sessions.db` — it will be recreated automatically |

---

## Project Structure

```
CodeVoir/
├── backend/
│   ├── main.py                        FastAPI server (35+ endpoints)
│   ├── requirements.txt               Python dependencies
│   ├── .env.example                   Environment variable template — copy to .env
│   └── app/
│       ├── core/config.py             Settings loaded from backend/.env
│       ├── dsa/                       DSA interview engine (18-node LangGraph state machine)
│       │   ├── graph.py               Compiled LangGraph graph
│       │   ├── state.py               Pydantic state models
│       │   ├── llm_text.py            OpenAI text generation via LiteLLM
│       │   ├── code_analysis.py       Tree-sitter static analysis
│       │   └── nodes/                 Graph nodes: intent, signals, evaluation, memory, report
│       ├── orchestration/             Per-round orchestrators
│       │   ├── dsa_graph.py           DSA round
│       │   ├── project_behavioral_graph.py  Project / behavioral round
│       │   └── cs_fundamentals_graph.py     CS fundamentals round
│       ├── services/
│       │   ├── llm/                   OpenAI provider (LiteLLM transport, health tracking)
│       │   ├── session_store.py       SQLite session persistence
│       │   ├── report_service.py      Feedback report builder
│       │   ├── personality_service.py Company-specific interviewer styles
│       │   └── interview_data_service.py  Problem bank and company configs
│       ├── learning_agent/            RAG-powered study assistant
│       ├── opportunities/             Job opportunity crawler (Unstop, Devfolio)
│       ├── runtime/testcases/         Code execution sandbox (Python, JS, Java, C, C++)
│       └── data/                      Problem datasets (DSA, CS, behavioral, company profiles)
│
├── frontend/
│   ├── vite.config.js                 Dev server (port 5176, proxies /api → 8000)
│   ├── package.json                   Node.js dependencies
│   ├── .env.local                     Frontend env (create manually — not committed)
│   └── src/
│       ├── App.jsx                    Main app shell (routing, auth, global state)
│       └── pages/
│           ├── InterviewPage.jsx      Interview session UI
│           ├── LearningAgentPage.jsx  Learning assistant UI
│           └── OpportunitiesPage.jsx  Job opportunities dashboard
│
├── scripts/
│   └── setup-w64devkit.ps1            Windows C/C++ toolchain installer
└── SETUP.md                           Detailed setup reference
```

---

## License

Private — all rights reserved.
