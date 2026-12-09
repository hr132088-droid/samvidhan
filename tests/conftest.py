"""Shared pytest configuration.

Disables Groq query expansion for all tests so the retrieval pipeline is
deterministic (local expansion only) and no real API calls are made from
the test suite.
"""

import os

os.environ["GROQ_EXPANSION"] = "0"
