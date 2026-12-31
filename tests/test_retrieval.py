from agentops.retrieval import retrieve


def ids(query, limit=2):
    return [doc.evidence_id for doc in retrieve(query, limit)]


def test_relevant_runbook_ranks_first():
    assert ids("DATABASE query latency") == ["runbook:database", "runbook:api"]


def test_ties_are_stable_and_limit_is_respected():
    assert ids("latency") == ["runbook:api", "runbook:database"]
    assert ids("latency", 1) == ["runbook:api"]


def test_empty_and_unmatched_queries():
    for query in ("", "!!!", "unrelated"):
        assert ids(query) == []
    assert ids("database", 0) == []


def test_repeated_tokens_do_not_inflate_rank():
    assert ids("api api database") == ids("api database")
