# BriefReady AI

### Understand. Clarify. Remember. Build.

**BriefReady AI** is an intelligent project planning and specification platform that transforms vague, incomplete, or confusing project ideas into structured, clear, and execution-ready project specifications.

It helps users identify missing requirements, resolve ambiguities, detect conflicting decisions, and generate comprehensive project guides through intelligent requirement analysis, persistent project memory, interactive clarification, and research-assisted insights.

---

## Overview

Turning an idea into a well-defined project specification can be challenging. Users often have incomplete requirements, unclear expectations, and conflicting project decisions.

BriefReady AI addresses these challenges by providing a structured workflow that helps users:

- Analyze incomplete and unclear project requirements.
- Identify missing information and ambiguities.
- Clarify requirements through interactive questions.
- Maintain project-specific context and memory.
- Detect conflicting requirements and scope changes.
- Evaluate project readiness.
- Generate detailed, execution-ready project documentation.

---

## Key Features

### 1. Intelligent Requirement Analysis
- Classifies requirements into Clear, Unclear, and Missing categories.
- Identifies ambiguous statements.
- Provides source-traced requirement explanations.

### 2. Assumption Firewall
Separates information into four categories:
- User Facts
- Approved Decisions
- AI Suggestions
- Unresolved Assumptions

This helps prevent unverified assumptions from becoming confirmed project requirements.

### 3. Persistent Project Memory
- Maintains isolated memory for individual projects.
- Uses TF-IDF and cosine similarity for contextual retrieval.
- Retrieves relevant information based on project context.

### 4. Interactive Clarification Engine
- Generates clarification questions with High, Medium, and Low priorities.
- Provides explanations for clarification requirements.
- Supports unknown responses.
- Identifies duplicate questions and potential conflicts.

### 5. Project Readiness Validation
- Evaluates project specification completeness.
- Uses a transparent readiness scoring formula.
- Identifies critical blockers before implementation.

### 6. Conflict and Scope Change Detection
- Detects contradictory requirements.
- Identifies changes between project versions.
- Highlights potential scope modifications.

### 7. Comprehensive Project Guide Generation
Generates a structured 25-section project guide containing relevant project planning and implementation information.

Includes:
- Project architecture
- Workflows
- Database and ER diagrams
- Implementation guidance
- Checklists
- Conditional ML recommendations
- Markdown and PDF exports

### 8. Research Discovery
- Integrates arXiv and Semantic Scholar APIs.
- Helps discover relevant academic research.
- Provides research-assisted project insights.

### 9. Multilingual Support
- English
- தமிழ் (Tamil)
- Tanglish

Supports multilingual understanding and interface localization.

### 10. Responsive User Interface
- Light and Dark themes.
- Collapsible desktop sidebar.
- Mobile navigation drawer.
- Responsive layouts.
- Interactive project workspace.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React 18, Vite |
| Styling | Tailwind CSS |
| Charts | Recharts |
| Icons | Lucide |
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| NLP | TF-IDF, Cosine Similarity |
| PDF Generation | ReportLab |
| Research APIs | arXiv, Semantic Scholar |
| Testing | Pytest |
| Development | VS Code, PowerShell |

---

## Project Structure

```text
BriefReady-AI/
│
├── backend/
│   ├── app/
│   │   ├── services/
│   │   └── main.py
│   ├── requirements.txt
│   └── venv/
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── index.html
│   └── package.json
│
├── tests/
│   └── test_briefready.py
│
├── docs/
│   ├── Architecture
│   ├── Deployment
│   ├── Demo Guide
│   └── Limitations
│
├── .env.example
├── .gitignore
└── README.md
```

---

## Installation and Setup

### Prerequisites

Make sure the following tools are installed:

- Python 3.12+
- Node.js and npm
- Git
- Visual Studio Code (recommended)

### 1. Clone the Repository

```bash
git clone https://github.com/sarathkumarraids2025/BriefReady-AI.git
cd BriefReady-AI
```

### 2. Configure Environment Variables

Create your environment file:

```powershell
Copy-Item .env.example .env
```

By default, the application supports a deterministic NLP engine with:

```env
LLM_PROVIDER=none
```

No external LLM API key is required for this default mode.

For optional live LLM integration, configure the provider and API key in `.env` according to the supported environment settings.

**Important:** Never commit your `.env` file or expose API keys publicly.

### 3. Start the Backend

Open the first terminal:

```powershell
cd backend
```

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start the FastAPI server:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 4. Start the Frontend

Open a second terminal:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm.cmd install
```

Start the Vite development server:

```powershell
npm.cmd run dev
```

Open the application:

```text
http://localhost:5173
```

**Note:** Keep both backend and frontend terminals running while using the application.

### 5. Run Automated Tests

From the project root:

```powershell
python -m pytest tests/test_briefready.py -v
```

---

## API and Backend

BriefReady AI uses FastAPI to provide backend services for:

- Project creation and management.
- Requirement analysis.
- Contextual project memory.
- Clarification management.
- Readiness validation.
- Conflict detection.
- Project guide generation.
- PDF export.

Explore the available API endpoints through the interactive Swagger documentation:

`http://127.0.0.1:8000/docs`

---

## Documentation

Additional project documentation:

- [Architecture Documentation](docs/)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Limitations](docs/LIMITATIONS.md)

---

## Project Objectives

BriefReady AI aims to make project planning more structured, transparent, and reliable by bridging the gap between an initial idea and a clearly defined implementation plan.

Its primary objectives are:

1. Reduce ambiguity in project requirements.
2. Improve requirement completeness.
3. Maintain consistent project context.
4. Prevent unverified assumptions.
5. Identify conflicts before development.
6. Generate structured implementation documentation.

---

## Future Enhancements

Potential improvements include:

- Advanced LLM-assisted requirement reasoning.
- Additional research integrations.
- Enhanced project collaboration.
- More comprehensive architecture visualization.
- Extended export formats.
- Improved project progress tracking.

---

