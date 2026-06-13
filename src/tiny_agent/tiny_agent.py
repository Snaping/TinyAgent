"""
TinyAgent shim: backward-compatible entry point.

This module maintains the original TinyAgent class name for backward
compatibility, but delegates all functionality to MainAgent.
"""
from src.core.main_agent import MainAgent


class TinyAgent(MainAgent):
    """
    Backward-compatible alias for MainAgent.

    The original TinyAgent class is now implemented as MainAgent
    in src/core/main_agent.py. This shim preserves the existing
    import path and class name.
    """

    pass
