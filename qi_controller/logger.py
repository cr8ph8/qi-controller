"""JSON logging for controller decisions."""

import json
import logging
from pathlib import Path
from typing import Optional

from qi_controller.models import Decision


class DecisionLogger:
    """JSON logger for controller decisions with run_id and session_id."""
    
    def __init__(self, log_file: Optional[str] = None):
        """
        Initialize decision logger.
        
        Args:
            log_file: Optional path to JSON log file. If None, logs to console only.
        """
        self.log_file = Path(log_file) if log_file else None
        
        # Setup Python logger
        self.logger = logging.getLogger("qi_controller.decisions")
        self.logger.setLevel(logging.INFO)
        
        # Console handler with JSON formatting
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        self.logger.addHandler(console_handler)
        
        # File handler if specified
        if self.log_file:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(self.log_file)
            file_handler.setLevel(logging.INFO)
            self.logger.addHandler(file_handler)
    
    def log_decision(self, decision: Decision) -> None:
        """
        Log a decision as JSON with run_id and session_id.
        
        Args:
            decision: Decision object to log
        """
        log_entry = {
            "run_id": decision.run_id,
            "session_id": decision.session_id,
            "decision": decision.decision.value,
            "q_value": decision.q_value,
            "energy": decision.energy,
            "mode": decision.mode.value,
            "policy_version": decision.policy_version,
            "timestamp": decision.timestamp.isoformat(),
        }
        
        # Log as JSON string
        self.logger.info(json.dumps(log_entry))
    
    def log_session_created(self, session_id: str) -> None:
        """
        Log session creation event.
        
        Args:
            session_id: ID of created session
        """
        log_entry = {
            "event": "session_created",
            "session_id": session_id,
        }
        self.logger.info(json.dumps(log_entry))
