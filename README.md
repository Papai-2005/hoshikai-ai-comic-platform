# HOSHIKAI — AI-Powered Comic & Manga Creation Platform

**HOSHIKAI** is an independent AI-powered comic and manga creation platform under development. Its goal is to help users turn story ideas or existing comic material into structured stories, chapters, and illustrated comic pages.

The project combines backend engineering, AI-assisted story development, and image-generation workflows.

> **Project status:** Active development / Experimental  
> HOSHIKAI is not production-ready. Some backend and story-planning features work, while the complete illustrated chapter-generation pipeline is still under development.

## Why HOSHIKAI?

Creating a comic involves multiple stages: developing a story, maintaining character consistency, planning chapters, generating artwork, arranging panels, and producing readable pages.

HOSHIKAI aims to bring these steps into one platform with AI-assisted workflows.

## Tech Stack

### Backend
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Pydantic

### Frontend
- React
- Vite
- JavaScript

### AI and Generation
- Ollama for local LLM experimentation
- Qwen3 1.7B for local text-generation experiments
- Cloudflare Workers AI image-generation integration (experimental)

## What Has Been Developed

The following components have been implemented during independent development.

### 1. Backend Foundation
- FastAPI application structure
- API routing and service organization
- PostgreSQL database integration
- SQLAlchemy models and persistence
- Alembic database migrations
- Health-check endpoint

### 2. Comic Upload and Processing
- Comic PDF upload endpoint
- PDF validation
- Text extraction
- PDF page rendering and retrieval

### 3. Story and Character Systems
- Character profile structures and persistence
- Story events and timelines
- Dialogue and location data
- Story continuity and story-memory structures

### 4. AI Integration
- Modular AI provider architecture
- Provider adapters
- Local Ollama integration for text generation
- Chapter-planning workflow

### 5. Testing
- Backend automated test suite
- Latest recorded test result: 235 passed, with one warning
- Database migration checks

## Current Implementation Status

| Component | Status |
|---|---|
| FastAPI backend foundation | Implemented |
| PostgreSQL integration | Implemented |
| PDF upload and validation | Implemented |
| PDF text extraction and page processing | Implemented |
| Character and story persistence | Implemented |
| Story continuity structures | Implemented |
| Local Ollama integration | Experimentally working |
| Chapter-plan generation | Successfully tested locally |
| Cloudflare image-generation test | Single-image test succeeded |
| Complete chapter image generation | Incomplete |
| Generated-image storage and retrieval | Needs debugging |
| Complete frontend-to-backend workflow | Needs end-to-end verification |
| Production deployment | Not completed |

**Known issue:** The chapter image-generation workflow has encountered a storage/retrieval path problem. The frontend attempted to retrieve a generated page from a `/storage/comic_output/...` path that was not present at the expected location. This needs to be traced and fixed before the complete workflow can be considered functional.

## What Needs to Be Done Next

We welcome developers interested in contributing to backend engineering, AI integration, image generation, and full-stack development.

### Priority 1 — Fix the Image Generation Pipeline
- Trace the chapter rendering workflow.
- Verify that generated images are actually written to the expected storage directory.
- Make storage paths consistent between the backend and frontend.
- Fix generated-image retrieval and serving.
- Add tests for the complete image-generation lifecycle.

### Priority 2 — Complete Chapter Generation
- Connect chapter plans to the image-generation workflow.
- Generate and persist comic page images.
- Handle failed generation requests and retries.
- Verify that multiple pages can be generated reliably.

### Priority 3 — Improve AI Workflows
- Improve story and chapter planning.
- Explore better local and hosted LLM integrations.
- Improve character and visual consistency.
- Make image-generation providers interchangeable.

### Priority 4 — Frontend Integration
- Connect frontend workflows to backend APIs.
- Improve loading, error, and retry states.
- Display generated chapters and pages reliably.
- Verify the complete user journey.

### Priority 5 — Reliability and Deployment
- Add end-to-end tests.
- Improve logging and error handling.
- Review file storage and configuration.
- Prepare a reliable deployment architecture.

## Who Can Contribute?

We are especially interested in connecting with:

- Python and FastAPI developers
- Backend engineers
- AI/ML engineers
- Generative AI and image-generation developers
- React developers
- Developers interested in open-source experimentation

You do not need to work on the entire project. Contributions to individual technical problems are welcome.

## How to Contribute

1. Explore the repository and read the existing implementation.
2. Check the open GitHub issues.
3. Pick a specific problem that matches your skills.
4. Discuss the proposed solution before making major architectural changes.
5. Submit a pull request with a clear explanation and relevant tests.

Please avoid large rewrites without discussing them first.

## Development Setup

### Backend

From the project root, create and activate your Python virtual environment, then install the backend dependencies using the project's dependency file.

Start the backend locally:

```bash
python -m uvicorn app.main:app --reload --app-dir backend
```

Backend address:

```text
http://127.0.0.1:8000
```

Health endpoint:

```text
http://127.0.0.1:8000/health
```

### Frontend

Configure the frontend API base URL:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Install the frontend dependencies and start the Vite development server from the frontend directory.

```bash
npm install
npm run dev
```

Frontend address:

```text
http://localhost:5173
```

### Important

- Configure environment variables locally.
- Never commit API keys, passwords, database credentials, or `.env` files.
- Check the existing project configuration and dependency files before running migrations or changing database settings.

## Project Vision

The long-term goal is to develop HOSHIKAI into a platform where users can create and develop their own comic and manga stories with AI assistance.

This is an independently developed project, and I am looking to connect with developers who enjoy building, experimenting, reviewing code, and solving real engineering problems.

**Interested in contributing or discussing the project?** Open an issue or reach out through GitHub or LinkedIn.
