# CodeVoir

### Discover. Prepare. Get Hired.

CodeVoir is an AI-powered career preparation platform that combines adaptive mock interviews, personalized learning, and opportunity discovery in one place. Through its AI Interview Engine, RAG-powered Learning Agent, and Opportunities Engine, it supports the journey from interview preparation to landing internships, jobs, and hackathons.

The platform leverages Agentic AI to deliver personalized interview preparation, real-time coding evaluation, and intelligent opportunity discovery. It supports 50+ interview scenarios, aggregates 10,000+ live opportunities, and combines LLM reasoning with Retrieval-Augmented Generation (RAG) to improve response reliability and recommendation quality.

---

## Features

### AI Interview Engine

CodeVoir conducts voice-first mock interviews that adapt to candidate performance while evaluating technical skills, communication, problem-solving, and behavioral signals.

#### DSA Interviews
Supports 50+ interview scenarios across DSA, System Design, Core CS, HR, and Behavioral interviews.
Delivers real-time AI feedback, improving evaluation consistency while reducing assessment time by ~60%.

#### CS Fundamentals Interviews
Practice company-oriented rounds covering Operating Systems, DBMS, Computer Networks, and Object-Oriented Programming through interactive discussions and follow-up questioning.

#### Project & Behavioral Interviews
Participate in resume-aware interviews that explore project decisions, technical trade-offs, implementation challenges, and behavioral competencies while assessing communication skills and interview readiness.

### AI Learning Agent

The Learning Agent transforms PDFs, URLs, GitHub repositories, and notes into an interactive learning workspace. Using RAG-powered retrieval, it generates notes, flashcards, flowcharts, from user-provided content.

### Opportunities Engine

The Opportunities Engine helps users discover jobs, internships, competitions, and hackathons through personalized recommendations and advanced filtering based on skills, interests, experience, eligibility, and deadlines.

### Authentication & Personalization

CodeVoir supports Google OAuth authentication. Users can revisit previous sessions, and track their interview history through persistent session storage.

---

## TECH STACK

**Frontend** React 19, Vite, Tailwind CSS, Monaco Editor, Three.js, Framer Motion

**Backend** FastAPI, Python, LangGraph, LiteLLM, Pydantic, Tree-sitter, SQLAlchemy

**AI & Data** GPT-4o Mini, Text-Embedding-3-Small, RAG Pipeline, SQLite, pdfplumber, PyPDF2

**Authentication & Voice** Google OAuth 2.0, JWT, ElevenLabs TTS, Web Speech API

**Opportunities & Code Execution** Unstop API, Devfolio API, AsyncIO Scheduler, GCC/G++, Java Runtime

## ARCHITECTURE

### AI Interview Engine

<p align="center">
  <img src="https://lightgoldenrodyellow-duck-956644.hostingersite.com/wp-content/uploads/2026/06/pipeline_dark-2-2.png" width="900"/>
</p>


### AI Learning Agent & Opportunities Engine

<table align="center">
  <tr>
    <td align="center">
      <img src="https://lightgoldenrodyellow-duck-956644.hostingersite.com/wp-content/uploads/2026/06/WhatsApp-Image-2026-06-01-at-10.32.03-PM-e1780334831695.jpeg" width="410"/>
    </td>
    <td align="center">
      <img src="https://lightgoldenrodyellow-duck-956644.hostingersite.com/wp-content/uploads/2026/06/WhatsApp-Image-2026-06-01-at-10.32.10-PM-e1780334593129.jpeg" width="700"/>
    </td>
  </tr>
</table>

## PREREQUISITES

- Python 3.11+
- Node.js 18+
- OpenAI API Key
- Google OAuth Credentials

---

## Environment Setup

### Backend Configuration (`backend/.env`)

Copy the example file:

```bash
cd backend

# macOS/Linux
cp .env.example .env

# Windows
copy .env.example .env
```

Configure the following variables:

#### LLM Configuration

```env
OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4o-mini
```

#### Authentication Configuration

```env
OAUTH_CLIENT_ID=
OAUTH_CLIENT_SECRET=
APP_AUTH_SECRET=change-this-to-any-random-string
```

#### Application Configuration

```env
FRONTEND_URL=http://127.0.0.1:5176
```

### Frontend Configuration (`frontend/.env.local`)

Create a `.env.local` file inside the frontend directory.

```env
VITE_API_URL=http://127.0.0.1:8000
```

---

## Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate environment

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment

# macOS/Linux
cp .env.example .env

# Windows
copy .env.example .env

# Start server
uvicorn main:app --reload --port 8000
```

SQLite databases are automatically created on first run:

```text
backend/data/sessions.db
backend/data/opportunities.db
```

No manual database setup is required.

---

## Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Open:

```text
http://127.0.0.1:5176
```

Chrome or Edge is recommended for the best Web Speech API experience.

---

## C/C++ Support

### Windows — Option A

```powershell
.\scripts\setup-w64devkit.ps1
```

### Windows — Option B (MSYS2)

Install MSYS2 and run:

```bash
pacman -Syu
pacman -S mingw-w64-x86_64-gcc
```

Add the following to PATH:

```text
C:\msys64\mingw64\bin
```

### macOS

```bash
xcode-select --install
```

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install build-essential
```

Verify installation:

```bash
gcc --version
g++ --version
```

---

## Java Support

### Windows

Install OpenJDK 17 and enable:

- Set JAVA_HOME
- Add Java to PATH

### macOS

```bash
brew install openjdk@17
```

### Linux (Ubuntu/Debian)

```bash
sudo apt install default-jdk
```

Verify installation:

```bash
java --version
javac --version
```

---

## Running CodeVoir

### Terminal 1 — Backend

```bash
cd backend
venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

### Terminal 2 — Frontend

```bash
cd frontend
npm run dev
```

Visit:

```text
http://127.0.0.1:5176
```
