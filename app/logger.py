import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import pandas as pd

# Create logs directory
LOGS_DIR = Path("logs")
LOGS_DIR.mkdir(exist_ok=True)

# Configure logging
def setup_logger(name: str, log_file: str, level=logging.INFO):
    """Setup logger with file and console handlers."""
    formatter = logging.Formatter(
        '%(asctime)s | %(name)s | %(levelname)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # File handler
    file_handler = logging.FileHandler(LOGS_DIR / log_file)
    file_handler.setFormatter(formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

# Create specialized loggers
api_logger = setup_logger('api', 'api.log')
query_logger = setup_logger('query', 'queries.log')
performance_logger = setup_logger('performance', 'performance.log')
error_logger = setup_logger('error', 'errors.log', level=logging.ERROR)


class QueryLogger:
    """Log and track all user queries for analysis."""
    
    def __init__(self):
        self.log_file = LOGS_DIR / "query_history.jsonl"
    
    def log_query(
        self,
        query: str,
        response: Dict[str, Any],
        response_time: float,
        endpoint: str,
        company_filter: Optional[str] = None
    ):
        """Log a query with full details."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "endpoint": endpoint,
            "query": query,
            "company_filter": company_filter,
            "response_time_seconds": round(response_time, 3),
            "success": response.get('success', False),
            "chunks_retrieved": response.get('metadata', {}).get('chunks_retrieved', 0),
            "compliance_score": response.get('compliance', {}).get('overall_score'),
            "safety_rank": response.get('safety', {}).get('rank'),
            "total_risks": response.get('risks', {}).get('total', 0),
            "error": response.get('error')
        }
        
        # Append to JSONL file
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        query_logger.info(
            f"Query: '{query[:50]}...' | Time: {response_time:.2f}s | "
            f"Success: {log_entry['success']}"
        )
    
    def get_query_stats(self, last_n: int = 100) -> Dict[str, Any]:
        """Get statistics from recent queries."""
        if not self.log_file.exists():
            return {"error": "No queries logged yet"}
    
        # Load queries
        queries = []
        with open(self.log_file, 'r', encoding='utf-8') as f:
            for line in f:
                queries.append(json.loads(line))
    
        # Get last N queries
        recent = queries[-last_n:] if len(queries) > last_n else queries
        
        if not recent:
            return {"error": "No queries found"}
    
        # Calculate statistics
        df = pd.DataFrame(recent)
        
        # Convert numpy types to native Python types
        stats = {
            "total_queries": int(len(recent)),
            "success_rate": float(df['success'].sum() / len(df) * 100) if len(df) > 0 else 0,
            "avg_response_time": float(df['response_time_seconds'].mean()),
            "min_response_time": float(df['response_time_seconds'].min()),
            "max_response_time": float(df['response_time_seconds'].max()),
            "avg_chunks_retrieved": float(df['chunks_retrieved'].mean()),
            "avg_compliance_score": float(df['compliance_score'].dropna().mean()) if df['compliance_score'].notna().any() else None,
            "avg_safety_rank": float(df['safety_rank'].dropna().mean()) if df['safety_rank'].notna().any() else None,
            "total_errors": int(df['error'].notna().sum()),
            "most_common_companies": {str(k): int(v) for k, v in df['company_filter'].value_counts().head(5).to_dict().items()} if 'company_filter' in df else {},
            "endpoints_used": {str(k): int(v) for k, v in df['endpoint'].value_counts().to_dict().items()}
        }
        
        return stats


class PerformanceMonitor:
    """Monitor system performance metrics."""
    
    def __init__(self):
        self.metrics_file = LOGS_DIR / "performance_metrics.jsonl"
    
    def log_retrieval_performance(
        self,
        query: str,
        num_chunks: int,
        retrieval_time: float,
        top_scores: list
    ):
        """Log retrieval performance metrics."""
        metric = {
            "timestamp": datetime.now().isoformat(),
            "type": "retrieval",
            "query_length": len(query),
            "num_chunks_retrieved": num_chunks,
            "retrieval_time_seconds": round(retrieval_time, 4),
            "top_score": max(top_scores) if top_scores else 0,
            "avg_score": sum(top_scores) / len(top_scores) if top_scores else 0,
            "min_score": min(top_scores) if top_scores else 0
        }
        
        self._write_metric(metric)
    
    def log_llm_performance(
        self,
        prompt_length: int,
        response_length: int,
        generation_time: float,
        success: bool
    ):
        """Log LLM generation performance."""
        metric = {
            "timestamp": datetime.now().isoformat(),
            "type": "llm_generation",
            "prompt_length": prompt_length,
            "response_length": response_length,
            "generation_time_seconds": round(generation_time, 3),
            "success": success,
            "tokens_per_second": response_length / generation_time if generation_time > 0 else 0
        }
        
        self._write_metric(metric)
    
    def log_scoring_performance(
        self,
        num_chunks: int,
        num_risks: int,
        scoring_time: float
    ):
        """Log risk scoring performance."""
        metric = {
            "timestamp": datetime.now().isoformat(),
            "type": "scoring",
            "num_chunks_analyzed": num_chunks,
            "num_risks_detected": num_risks,
            "scoring_time_seconds": round(scoring_time, 4),
            "chunks_per_second": num_chunks / scoring_time if scoring_time > 0 else 0
        }
        
        self._write_metric(metric)
    
    def _write_metric(self, metric: Dict):
        """Write metric to file."""
        with open(self.metrics_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(metric) + '\n')
    
    def get_performance_summary(self, last_n: int = 100) -> Dict[str, Any]:
        """Get performance summary."""
        if not self.metrics_file.exists():
            return {"error": "No metrics logged yet"}
        
        metrics = []
        with open(self.metrics_file, 'r', encoding='utf-8') as f:
            for line in f:
                metrics.append(json.loads(line))
        
        recent = metrics[-last_n:] if len(metrics) > last_n else metrics
        
        if not recent:
            return {"error": "No metrics found"}
        
        df = pd.DataFrame(recent)
        
        summary = {
            "total_operations": int(len(recent)),
            "by_type": {str(k): int(v) for k, v in df['type'].value_counts().to_dict().items()}
        }
        
        # Retrieval stats
        retrieval = df[df['type'] == 'retrieval']
        if len(retrieval) > 0:
            summary['retrieval'] = {
                "avg_time": float(retrieval['retrieval_time_seconds'].mean()),
                "avg_chunks": float(retrieval['num_chunks_retrieved'].mean()),
                "avg_top_score": float(retrieval['top_score'].mean())
            }
        
        # LLM stats
        llm = df[df['type'] == 'llm_generation']
        if len(llm) > 0:
            summary['llm'] = {
                "avg_time": float(llm['generation_time_seconds'].mean()),
                "success_rate": float(llm['success'].sum() / len(llm) * 100),
                "avg_tokens_per_second": float(llm['tokens_per_second'].mean())
            }
        
        # Scoring stats
        scoring = df[df['type'] == 'scoring']
        if len(scoring) > 0:
            summary['scoring'] = {
                "avg_time": float(scoring['scoring_time_seconds'].mean()),
                "avg_risks_detected": float(scoring['num_risks_detected'].mean()),
                "avg_chunks_per_second": float(scoring['chunks_per_second'].mean())
            }
        
        return summary


class EvaluationTracker:
    """Track retrieval quality and answer relevance."""
    
    def __init__(self):
        self.eval_file = LOGS_DIR / "evaluations.jsonl"
    
    def log_retrieval_quality(
        self,
        query: str,
        retrieved_chunks: list,
        relevant_found: bool,
        feedback: Optional[str] = None
    ):
        """Log retrieval quality evaluation."""
        eval_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "retrieval_quality",
            "query": query,
            "num_chunks": len(retrieved_chunks),
            "companies_retrieved": list(set([c.get('company') for c in retrieved_chunks])),
            "top_score": max([c.get('score', 0) for c in retrieved_chunks]) if retrieved_chunks else 0,
            "relevant_found": relevant_found,
            "feedback": feedback
        }
        
        self._write_eval(eval_entry)
    
    def log_answer_quality(
        self,
        query: str,
        answer: str,
        user_rating: Optional[int] = None,
        feedback: Optional[str] = None
    ):
        """Log answer quality evaluation."""
        eval_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "answer_quality",
            "query": query,
            "answer_length": len(answer),
            "user_rating": user_rating,  # 1-5 scale
            "feedback": feedback
        }
        
        self._write_eval(eval_entry)
    
    def _write_eval(self, eval_entry: Dict):
        """Write evaluation to file."""
        with open(self.eval_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(eval_entry) + '\n')
    
    def get_evaluation_summary(self) -> Dict[str, Any]:
        """Get evaluation summary."""
        if not self.eval_file.exists():
            return {"error": "No evaluations logged yet"}
        
        evals = []
        with open(self.eval_file, 'r', encoding='utf-8') as f:
            for line in f:
                evals.append(json.loads(line))
        
        if not evals:
            return {"error": "No evaluations found"}
        
        df = pd.DataFrame(evals)
        
        summary = {
            "total_evaluations": int(len(evals)),
            "by_type": {str(k): int(v) for k, v in df['type'].value_counts().to_dict().items()}
        }
        
        # Retrieval quality
        retrieval = df[df['type'] == 'retrieval_quality']
        if len(retrieval) > 0:
            summary['retrieval_quality'] = {
                "total": int(len(retrieval)),
                "relevant_found_rate": float(retrieval['relevant_found'].sum() / len(retrieval) * 100),
                "avg_top_score": float(retrieval['top_score'].mean())
            }
        
        # Answer quality
        answers = df[df['type'] == 'answer_quality']
        if len(answers) > 0 and 'user_rating' in answers:
            ratings = answers['user_rating'].dropna()
            if len(ratings) > 0:
                summary['answer_quality'] = {
                    "total_rated": int(len(ratings)),
                    "avg_rating": float(ratings.mean()),
                    "rating_distribution": {str(k): int(v) for k, v in ratings.value_counts().to_dict().items()}
                }
        
        return summary


# Initialize global instances
query_logger_instance = QueryLogger()
performance_monitor = PerformanceMonitor()
evaluation_tracker = EvaluationTracker()


# Test logging system
def test_logging_system():
    """Test the logging system."""
    print("="*70)
    print("LOGGING SYSTEM TEST")
    print("="*70 + "\n")
    
    # Test query logging
    print("TEST 1: Query Logging")
    print("-"*70)
    query_logger_instance.log_query(
        query="What data is collected?",
        response={
            "success": True,
            "metadata": {"chunks_retrieved": 5},
            "compliance": {"overall_score": 67.8},
            "safety": {"rank": 5.2},
            "risks": {"total": 15}
        },
        response_time=2.35,
        endpoint="/ask"
    )
    print("Query logged successfully\n")
    
    # Test performance logging
    print("TEST 2: Performance Logging")
    print("-"*70)
    performance_monitor.log_retrieval_performance(
        query="test query",
        num_chunks=10,
        retrieval_time=0.45,
        top_scores=[0.89, 0.85, 0.82]
    )
    performance_monitor.log_llm_performance(
        prompt_length=500,
        response_length=200,
        generation_time=3.2,
        success=True
    )
    print("Performance metrics logged\n")
    
    # Test evaluation logging
    print("TEST 3: Evaluation Logging")
    print("-"*70)
    evaluation_tracker.log_retrieval_quality(
        query="test",
        retrieved_chunks=[{"company": "Google", "score": 0.89}],
        relevant_found=True
    )
    print("Evaluation logged\n")
    
    print("="*70)
    print("Logging system test complete")
    print(f"Logs saved in: {LOGS_DIR.absolute()}")
    print("="*70)


if __name__ == "__main__":
    test_logging_system()