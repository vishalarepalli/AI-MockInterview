# AI INTERVIEW BUDDY

> **Tagline:** Practice Smarter. Interview Better.

AI Interview Buddy is an enterprise-grade, production-quality AI-powered interview preparation platform. It simulates real-world senior technical and behavioral interview panels powered by **Google Gemini**, offering adaptive question progression, speech recognition & transcription, 5-dimension candidate rubrics, and deep historical analytics.

---

## 🌟 Key Features

1. **Cinematic 3D Visual Identity**:
   - High-performance 3D AI Orb built using Three.js & `@react-three/fiber` that procedurally distorts and pulses in response to user state and speech activity.
   - Tailored SaaS dark theme using Deep Navy (`#0B1020`), Dark Slate (`#151C2E`), Muted Electric Blue (`#7189FF`), Soft Violet (`#9B8CFF`), and Clean White (`#F5F6FA`).

2. **Dual Interaction Modes**:
   - **Text Mode**: Keyboard answer editor with real-time word/character count, draft autosave to `localStorage`, and timer tracking.
   - **Voice Mode**: Integrated speech-to-text powered by the browser Web Speech API with real-time recognized transcript editing, dynamic audio waveforms, and fallback to text mode.

3. **Intelligent Adaptive Interview Engine**:
   - Tailored to 7 engineering roles: *Python Developer, Java Developer, Frontend Developer, Backend Developer, Full Stack Developer, SQL Developer, and Software Engineer*.
   - 3 Interview Types: *Technical, Behavioral (STAR), and HR Cultural Fit*.
   - Dynamic difficulty adjustment: Strong answers trigger deeper architectural/edge-case follow-ups; struggling answers trigger diagnostic foundational follow-ups.

4. **5-Dimension Candidate Rubrics**:
   - Evaluates each response across:
     - 🧠 **Technical Knowledge** (Accuracy of terminology, internals, algorithms)
     - 🗣️ **Communication Clarity** (Conciseness, articulation, structure)
     - 🎯 **Answer Relevance** (Directly answering without drifting)
     - 🧩 **Completeness** (Trade-offs, edge cases, failure recovery)
     - 💡 **Problem Solving** (Analytical reasoning and design intuition)
   - Exemplary senior-level sample answers and missing concept breakdowns.

5. **Curated Question Bank**:
   - 10 Technical and Behavioral categories: *Python, Java, SQL, DBMS, Operating Systems, Computer Networks, Data Structures, HTML/CSS/JavaScript, HR, and Behavioral Questions*.
   - Search, difficulty filtering, bookmarking/favorites with database persistence, and one-click single-question practice launcher.

6. **Student Performance Analytics & History**:
   - Interactive charts built with **Recharts**: 7-day performance trend line, 5-dimension radar chart, and weak-topic distribution.
   - Historical archive comparing each session score against historical candidate averages.

7. **Production Security & Architecture**:
   - Relational database schema with SQLAlchemy and Alembic migrations.
   - Bcrypt password hashing and JWT bearer authentication.
   - Strict tenant-level user data isolation ensuring candidates cannot access other users' interview records.

---

## 🏗️ Architecture & Project Structure

```
ai-interview-buddy/
├── backend/
│   ├── alembic/                 # Database migrations (Alembic)
│   ├── app/
│   │   ├── core/                # Configuration, JWT security, password hashing
│   │   ├── database/            # SQLAlchemy session, engine, base, and seed data
│   │   ├── models/              # Relational models: User, Interview, Question, Answer, Feedback, Report
│   │   ├── routers/             # REST endpoints: auth, users, interviews, questions, question_bank, analytics
│   │   ├── schemas/             # Pydantic validation schemas
│   │   ├── services/            # Gemini AI service, interview engine, analytics calculations
│   │   └── main.py              # FastAPI entry point, CORS, startup hooks
│   ├── tests/
│   │   └── test_api.py          # Pytest automated test suite (11 test suites)
│   ├── requirements.txt         # Pinned backend dependencies
│   ├── Dockerfile               # Production container definition
│   └── .env.example             # Backend environment template
├── frontend/
│   ├── src/
│   │   ├── components/          # 3D AI Orb, Navbar, Footer, ProtectedRoute, AudioWaveform, ScoreGauge
│   │   ├── context/             # AuthContext (JWT session management)
│   │   ├── pages/               # Landing, Login, Register, Forgot/Reset Password, Dashboard, Config, Room, Report, History, QuestionBank, Profile
│   │   ├── services/            # Axios API client with bearer token interceptors
│   │   ├── types/               # TypeScript interfaces
│   │   ├── App.tsx              # React Router v6 routing
│   │   ├── main.tsx             # React entry point
│   │   └── index.css            # Tailwind custom styling & theme tokens
│   ├── tailwind.config.js       # Palette configuration (#0B1020, #7189FF, etc.)
│   ├── vite.config.ts           # Vite bundler configuration
│   ├── package.json             # Pinned frontend dependencies
│   └── .env.example             # Frontend environment template
├── render.yaml                  # Render deployment blueprint
└── README.md                    # Project documentation
```

---

## 🚀 Quickstart Local Setup

### 1. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
copy .env.example .env
# Edit .env and supply GEMINI_API_KEY from https://aistudio.google.com/
# (If left blank, the built-in intelligent heuristic engine will handle mock interviews gracefully)

# Run migrations and seed database
alembic upgrade head
python -m app.database.seed

# Start backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend Swagger API documentation will be available at:
👉 **http://localhost:8000/docs**

---

### 2. Frontend Setup

In a new terminal window:

```bash
cd frontend

# Install dependencies
npm install

# Start Vite dev server
npm run dev
```

Frontend application will be live at:
👉 **http://localhost:5173**

---

## 🧪 Running the Test Suite

The backend includes automated integration and unit tests covering user registration, login, JWT authorization, protected routes, question generation, answer evaluation, data isolation, question bank favorites, and analytics.

Execute tests via:

```bash
cd backend
.\venv\Scripts\pytest -v tests/test_api.py
```

*Status: 11 / 11 tests passing.*

---

## 🌐 Production Deployment Guide

### Frontend Deployment (Vercel)
1. Push this repository to GitHub.
2. In the Vercel Dashboard, select **Add New Project** and pick the repository.
3. Configure:
   - **Framework Preset**: Vite
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
4. Set Environment Variable:
   - `VITE_API_URL`: URL of your deployed backend (e.g. `https://ai-interview-buddy-backend.onrender.com`)
5. Click **Deploy**. SPA rewrites are already configured in `frontend/vercel.json`.

---

### Backend Deployment (Render)
1. In the Render Dashboard, create a **New Web Service** connected to your repository.
2. Configure:
   - **Root Directory**: `backend`
   - **Environment**: Python
   - **Build Command**: `pip install -r requirements.txt && alembic upgrade head`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Add Environment Variables:
   - `DATABASE_URL`: Your PostgreSQL connection string (`postgresql+psycopg2://...`)
   - `GEMINI_API_KEY`: Your Google AI Studio API key
   - `SECRET_KEY`: A secure random JWT signing key
   - `ALLOWED_ORIGINS`: Comma-separated domains including your Vercel frontend URL
4. Alternatively, deploy directly via the included `render.yaml` Blueprint.

---

### Database Hosting (PostgreSQL)
- Connect any PostgreSQL 14+ instance (Neon, Supabase, AWS RDS, or Render PostgreSQL).
- Supply the connection string to `DATABASE_URL` in your backend `.env` file.
- Execute `alembic upgrade head` to run schema migrations.
