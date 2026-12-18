"""Lightweight tests for the agent module."""
import pytest
from app.pipeline.agent import run_agent, AgentState, _should_retry, _build_retry_query

# Mock data for testing
@pytest.fixture
def mock_state():
    return AgentState(
        query="test query",
        session_id="test-session",
        db_path="test.db",
        expanded={},
        candidates=[("test-article-1", 0.8, 0.7, "III")],
        verified=[],
        steps=[]
    )

def test_run_agent_basic():
    """Test that run_agent executes without errors and returns proper structure."""
    result = run_agent(
        query="test query",
        session_id="test-session",
        db_path="test.db"
    )

    assert "status" in result
    assert "cards" in result
    assert "agent_steps" in result
    assert isinstance(result["agent_steps"], list)

def test_retry_logic(mock_state):
    """Test the retry logic in _should_retry function."""
    # Case 1: No verified candidates - should retry
    state_no_verified = AgentState(
        query="test query",
        session_id="test-session",
        db_path="test.db",
        expanded={},
        candidates=[],
        verified=[],
        steps=[]
    )
    assert _should_retry(state_no_verified) == True

    # Case 2: Weak verification - should retry
    state_weak = AgentState(
        query="test query",
        session_id="test-session",
        db_path="test.db",
        expanded={},
        candidates=[("test-article-1", 0.8, 0.001, "III")],  # Very low RRF
        verified=[],  # No verified candidates
        steps=[],
        retry_count=0
    )
    assert _should_retry(state_weak) == True

    # Case 3: Strong verification - should not retry
    state_strong = AgentState(
        query="test query",
        session_id="test-session",
        db_path="test.db",
        expanded={},
        candidates=[("test-article-1", 0.8, 0.9, "III")],  # High RRF
        verified=[{"article_id": "test-article-1", "article_id": "test-article-1", "rrf": 0.9, "part_num": "III"}],
        steps=[],
        retry_count=0
    )
    assert _should_retry(state_strong) == False

def test_build_retry_query():
    """Test that retry query builds correctly."""
    state = AgentState(
        query="test query about rights",
        session_id="test-session",
        db_path="test.db",
        expanded={},
        candidates=[("test-article-1", 0.8, 0.7, "III")],
        verified=[{"article_id": "test-article-1", "article_id": "test-article-1", "rrf": 0.7, "part_num": "III"}],
        steps=[],
        retry_count=0
    )

    retry_query = _build_retry_query(state)
    # Should include original query and article reference
    assert "test query about rights" in retry_query
    assert "test-article-1" in retry_query

if __name__ == "__main__":
    pytest.main()