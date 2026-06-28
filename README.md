# ClauseGuard

**AI-Powered Privacy Policy Analysis and GDPR Compliance Detection Platform**

ClauseGuard is a full-stack AI platform that automatically analyzes privacy policies for compliance risks, assigns quantified compliance scores, and surfaces actionable insights through an interactive dashboard. It bridges the gap between complex legal language and user understanding by combining semantic search, large-scale NLP embeddings, and GDPR-aligned risk classification.

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Results](#results)
- [References](#references)
- [Team](#team)

---

## Overview

Privacy policies are among the most widely accepted yet least understood legal documents on the internet. Users routinely agree to broad data collection, third-party sharing, and indefinite retention clauses without any meaningful comprehension of the risks involved. Manual review is time-consuming, requires legal expertise, and makes cross-company comparison virtually impossible.

ClauseGuard addresses this by building an intelligent document analysis pipeline that processes raw privacy policy text, evaluates it against 12 established GDPR privacy categories, and produces a 0-100 compliance score with severity-tagged risk breakdowns. The system further supports conversational querying of policies and downloadable compliance reports.

---

## Problem Statement

- Privacy policies average 3,000+ words written in dense legal language, creating a significant information asymmetry between service providers and end users.
- Vague clauses around data collection, retention, and sharing are routinely buried and difficult to surface through manual reading.
- No scalable, automated tool exists that provides quantitative compliance scoring aligned with global privacy standards (GDPR) while remaining accessible to non-legal users.
- Cross-company policy comparison is currently not feasible without specialized legal teams.

ClauseGuard resolves each of these gaps through automated analysis, semantic retrieval, and visual risk presentation.

---

## Key Features

- **Automated Compliance Scoring** — Evaluates privacy policies on a 0-100 scale aligned with GDPR requirements.
- **12-Category Risk Classification** — Detects compliance gaps across multiple privacy dimensions including data collection, retention, third-party sharing, user rights, and more.
- **Severity-Based Risk Tagging** — Each detected risk is tagged with a severity level (Critical / High / Medium / Low) for prioritized action.
- **Semantic Policy Search** — Qdrant-backed vector search powered by sentence-transformer embeddings enables precise retrieval of relevant policy clauses.
- **Conversational Querying** — Users can ask natural language questions about a policy and receive targeted, clause-level responses.
- **Policy Comparison Dashboard** — Side-by-side compliance comparison across multiple companies with visual analytics.
- **Downloadable Reports** — Export compliance analysis as structured reports for further review or documentation.
- **Policy Tracking** — Monitor and track policy changes over time across companies.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | FastAPI (Python) |
| Vector Store | Qdrant |
| Embeddings | Sentence Transformers |
| Frontend | React |
| Compliance Standard | GDPR |
| Scoring Engine | Custom Rule-Based + Semantic Pipeline |

---

## Architecture

```
Privacy Policy Input (URL / Text Upload)
        |
        v
Text Extraction & Preprocessing
        |
        v
Sentence Transformer Embedding Generation
        |
        v
Qdrant Vector Store (Semantic Indexing)
        |
        v
GDPR Category Classifier (12 Categories)
        |
        v
Severity Tagger + Compliance Scorer (0-100)
        |
        v
FastAPI Backend <----> React Dashboard
        |
        v
Conversational Query Interface + Downloadable Report
```

---

## Installation

### Prerequisites

- Python 3.9+
- Node.js 18+
- Qdrant (local instance or cloud)

### Backend Setup

```bash
# Clone the repository
git clone https://github.com/Sagar-7845/ClauseGuard.git
cd ClauseGuard

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Start Qdrant (Docker recommended)
docker pull qdrant/qdrant
docker run -p 6333:6333 qdrant/qdrant

# Start the FastAPI server
uvicorn main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The application will be available at `http://localhost:5173` with the API running at `http://localhost:8000`.

---

## Usage

1. **Upload or paste a privacy policy** — Provide a URL or paste raw policy text into the dashboard.
2. **Run compliance analysis** — The system processes the document, generates embeddings, and classifies clauses against GDPR categories.
3. **Review the compliance score** — A 0-100 score is displayed alongside a severity breakdown across the 12 risk categories.
4. **Query the policy** — Use the conversational interface to ask specific questions about clauses or data practices.
5. **Compare policies** — Add multiple companies to compare compliance scores side-by-side.
6. **Download the report** — Export the full analysis as a structured compliance report.

---

## Project Structure

```
ClauseGuard/
|-- backend/
|   |-- main.py                  # FastAPI application entry point
|   |-- routes/                  # API route definitions
|   |-- services/
|   |   |-- analyzer.py          # Core compliance analysis pipeline
|   |   |-- embedder.py          # Sentence transformer embedding generation
|   |   |-- scorer.py            # Compliance scoring engine
|   |   |-- classifier.py        # GDPR category classifier
|   |-- qdrant_client.py         # Qdrant vector store integration
|   |-- models/                  # Pydantic request/response models
|   |-- requirements.txt
|
|-- frontend/
|   |-- src/
|   |   |-- components/          # React UI components
|   |   |-- pages/               # Dashboard, Analysis, Compare views
|   |   |-- api/                 # API call wrappers
|   |-- package.json
|
|-- README.md
```

---

## Results

- Accurate multi-category risk classification across 12 GDPR-aligned privacy dimensions.
- Quantitative 0-100 compliance scores enabling consistent, comparable evaluation across different companies and policy versions.
- Severity-tagged findings (Critical / High / Medium / Low) providing actionable prioritization.
- Demonstrated that AI-powered analysis can make complex legal privacy policies understandable and comparable for non-expert users.
- Conversational querying capability enabling targeted clause-level retrieval without manual document review.

---

## References

1. S. Kokila and D. K. Hanirex, "Effective Machine Learning Approach for Identification of Unlawful Practices in Online Terms of Service," *2024 Second International Conference on Intelligent Cyber Physical Systems and Internet of Things (ICoICI)*, Coimbatore, India, 2024, pp. 1095-1101. doi: [10.1109/ICoICI62503.2024.10696000](https://doi.org/10.1109/ICoICI62503.2024.10696000)

2. Dadas, S., Kozłowski, M., Poświata, R. et al., "A support system for the detection of abusive clauses in B2C contracts," *Artificial Intelligence and Law*, 2024. doi: [10.1007/s10506-024-09408-8](https://doi.org/10.1007/s10506-024-09408-8)

---

## Team

**Sagar Govalkar** — [GitHub](https://github.com/Sagar-7845)

**Jidneya Kadam**

**Taranjeet Singh Kalsi**

**Project Guide:** Dr Anant Nimkar

**Institution:** Department of Computer Engineering, Sardar Patel Institute of Technology (SPIT), Mumbai — Academic Year 2025-26

---

*Built as part of the B.Tech Computer Engineering program at SPIT under the guidance of Dr Anant Nimkar.*
