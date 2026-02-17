"""
API Routes
"""
from fastapi import APIRouter, HTTPException, status
from app.api.models import QueryRequest, QueryResponse, HealthResponse
from app.core.orchestrator import AgentOrchestrator
from app.utils.logger import setup_logger
from config.settings import settings
import time

logger = setup_logger(__name__)
router = APIRouter()

# Initialize orchestrator (singleton)
orchestrator = None

def get_orchestrator():
    """Get or create orchestrator instance"""
    global orchestrator
    if orchestrator is None:
        logger.info("Initializing orchestrator...")
        orchestrator = AgentOrchestrator()
    return orchestrator

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    """
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        model=settings.model_name
    )

@router.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process user query and return AI response
    
    Args:
        request: QueryRequest with user's question
        
    Returns:
        QueryResponse with AI answer
    """
    try:
        logger.info(f"Received query: {request.query[:50]}...")
        start_time = time.time()
        
        # Get orchestrator
        agent = get_orchestrator()
        
        # Process query
        answer = agent.run(request.query)
        
        # Calculate response time
        response_time = time.time() - start_time
        
        return QueryResponse(
            success=True,
            answer=answer,
            session_id=request.session_id,
            metadata={
                "response_time": round(response_time, 2),
                "query_length": len(request.query)
            }
        )
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process query: {str(e)}"
        )

@router.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Smart Research Assistant API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }
