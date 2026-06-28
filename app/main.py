from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

# Import our cleaned modules
from .complete_analysis import CompletePrivacyAnalyzer
from .explainer import PrivacyScoreExplainer
from .recommender import PrivacyRecommendationEngine
from .policy_generator import PrivacyPolicyGenerator
from .pdf_generator import PrivacyReportGenerator

app = FastAPI(
    title="ClauseGuard API", 
    version="3.1", 
    description="LLM-Powered Privacy Analysis with Evidence Highlighting"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

llmObj = LLMHandler()
gdprComplianceCheckerObj = GDPRComplianceChecker()
privacyPolicyRetrieverObj = PrivacyPolicyRetriever()

# Initialize Singletons
analyzer = CompletePrivacyAnalyzer(
    llmObj, gdprComplianceCheckerObj, privacyPolicyRetrieverObj
)
explainer = PrivacyScoreExplainer(llmObj)
recommender = PrivacyRecommendationEngine(llmObj)
policy_gen = PrivacyPolicyGenerator(llmObj)
pdf_gen = PrivacyReportGenerator()
print("✅ Services Ready")

# --- Request Models ---
class AskRequest(BaseModel):
    question: str = Field(..., description="User question about the policy")
    company_filter: Optional[str] = Field(None, description="Specific company to query")
    top_k: int = Field(5, description="Number of chunks to retrieve")


class AnalyzeRequest(BaseModel):
    company: str = Field(..., description="Company name to analyze")
    top_k: int = Field(15, description="Chunks to use for scoring")

class AskRequest(BaseModel):
    question: str = Field(..., description="User question about the policy")
    company_filter: Optional[str] = Field(None, description="Specific company to query")
    top_k: int = Field(5, description="Number of chunks to retrieve")

class AnalyzeRequest(BaseModel):
    company: str = Field(..., description="Company name to analyze")
    top_k: int = Field(15, description="Chunks to use for scoring")

class ExplainRequest(BaseModel):
    company: str
    score_result: Dict[str, Any] = Field(..., description="Output from /analyze-v2")

class RecommendRequest(BaseModel):
    company: str
    score_result: Dict[str, Any]
    explanation: Optional[Dict[str, Any]] = None

class GenerateRequest(BaseModel):
    company: str
    recommendations: Dict[str, Any]

class PDFRequest(BaseModel):
    company: str


class PDFRequest(BaseModel):
    company: str


# --- Endpoints ---

@app.get("/")
def health_check():
    return {
        "status": "active",
        "engine": "Ollama Llama 3.2",
        "features": ["Evidence Highlighting", "GDPR Mapping", "Chatbot"],
    }


@app.get("/companies")
def get_companies():
    """Returns list of companies indexed in Qdrant."""
    return {"companies": analyzer.rag.retriever.get_company_list()}

# --- 1. Chatbot Endpoint ---
@app.post("/ask")
async def ask_policy(request: AskRequest):
    """
    Ask a question about a specific privacy policy.
    Returns the answer + source evidence.
    """
    result = analyzer.rag.ask_question(
        question=request.question,
        top_k=request.top_k,
        company_filter=request.company_filter
    )
    
    if not result['success']:
        raise HTTPException(status_code=404, detail=result.get('error'))
    
    return result

@app.post("/ask")
async def ask_policy(request: AskRequest):
    """
    Ask a question about a specific privacy policy.
    Returns the answer + source evidence.
    """
    result = analyzer.rag.ask_question(
        question=request.question,
        top_k=request.top_k,
        company_filter=request.company_filter,
    )

    if not result["success"]:
        raise HTTPException(status_code=404, detail=result.get("error"))

    return result


@app.post("/analyze-v2")
async def analyze_policy(request: AnalyzeRequest):
    """
    Step 1: Analyze Policy.
    Returns Scores, Severity, Reasoning, EVIDENCE QUOTES, and GDPR REFERENCES.
    """
    result = analyzer.comprehensive_policy_analysis(request.company, request.top_k)

    if not result["success"]:
        raise HTTPException(status_code=404, detail=result.get("error"))

    return result

# --- 3. Explanation Endpoint ---
@app.post("/explain")
async def explain_score(request: ExplainRequest):
    """
    Step 2: Explain Scores (Natural Language Summary).
    """
    return explainer.explain_score(request.score_result, request.company)

# --- 4. Recommendation Endpoint ---
@app.post("/recommend")
async def get_recommendations(request: RecommendRequest):
    """
    Step 3: Get Actionable Advice for Users and Stakeholders.
    """
    # Create a minimal explanation if not provided to avoid errors
    explanation = request.explanation or {}
    return recommender.generate_recommendations(request.score_result, explanation, request.company)

# --- 5. Policy Rewrite Endpoint ---
@app.post("/generate-improved-policy")
async def generate_policy_rewrite(request: GenerateRequest):
    """
    Step 4: Rewrite policy text based on recommendations.
    """
    # Retrieve original text context for the rewriter
    chunks = analyzer.rag.retriever.retrieve(
        f"{request.company} privacy policy", top_k=5
    )
    if not chunks:
        raise HTTPException(status_code=404, detail="Original policy text not found")

    original_text = "\n".join([c["text"] for c in chunks])

    result = policy_gen.generate_improved_policy(original_text, request.recommendations)
    return result

# --- 6. All-in-One Workflow ---
@app.post("/complete-workflow")
async def complete_workflow(company: str):
    """
    Runs the full Analyze -> Explain -> Recommend loop internally.
    Optimized: No duplicate API calls. Returns everything needed for the dashboard.
    """
    # 1. Analyze
    analysis = analyzer.comprehensive_policy_analysis(company)
    if not analysis['success']:
        raise HTTPException(status_code=404, detail=analysis.get('error'))
    
    score_result = analysis['score_result']

    # 2. Explain
    explanation = explainer.explain_score(score_result, company)

    # 3. Recommend
    recs = recommender.generate_recommendations(
        score_result, explanation, request.company
    )

    return {
        "company": request.company,
        "analysis": score_result,
        "explanation": explanation,
        "recommendations": recs,
    }

# --- 7. PDF Report ---
@app.post("/generate-pdf-report")
async def generate_pdf(request: PDFRequest):
    """
    Generates a downloadable PDF report (Emoji-safe).
    Runs the analysis workflow on-the-fly if needed.
    """
    # Run workflow to get fresh data
    analysis = analyzer.comprehensive_policy_analysis(request.company)
    if not analysis["success"]:
        raise HTTPException(status_code=404, detail="Company not found")

    score_result = analysis["score_result"]
    explanation = explainer.explain_score(score_result, request.company)
    recs = recommender.generate_recommendations(
        score_result, explanation, request.company
    )

    # Generate PDF
    pdf_buffer = pdf_gen.generate_comprehensive_report(request.company, analysis, recs)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename={request.company}_ClauseGuard_Report.pdf"
        },
    )


if __name__ == "__main__":
    import uvicorn

    # Use 0.0.0.0 to make it accessible if running inside Docker
    uvicorn.run(app, host="0.0.0.0", port=8000)
