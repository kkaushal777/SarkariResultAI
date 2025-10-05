"""
Adapters module

This module exports all the exam-specific adapters implemented in the project.
"""

from src.adapters.railway_teacher_adapter import RRBRailwayTeacherAdapter
from src.adapters.ntpc_adapter import RRBNTPCAdapter
from src.adapters.ssc_selection_post_adapter import SSCSelectionPostAdapter
from src.adapters.ib_security_assistant_adapter import IBSecurityAssistantAdapter

# Export the adapter classes for dynamic loading by the adapter manager
ADAPTER_CLASSES = [
    RRBRailwayTeacherAdapter,
    RRBNTPCAdapter,
    SSCSelectionPostAdapter,
    IBSecurityAssistantAdapter
]