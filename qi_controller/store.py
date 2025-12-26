"""In-memory store for session states."""

from typing import Optional

from qi_controller.models import QuotientState


class SessionStore:
    """In-memory store for session quotient states."""
    
    def __init__(self):
        """Initialize empty store."""
        self._sessions: dict[str, QuotientState] = {}
    
    def create_session(self, session_id: str) -> QuotientState:
        """
        Create a new session with initial quotient state.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            New QuotientState initialized to 0
        """
        state = QuotientState(session_id=session_id)
        self._sessions[session_id] = state
        return state
    
    def get_session(self, session_id: str) -> Optional[QuotientState]:
        """
        Retrieve a session state by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            QuotientState if exists, None otherwise
        """
        return self._sessions.get(session_id)
    
    def session_exists(self, session_id: str) -> bool:
        """
        Check if a session exists.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if session exists, False otherwise
        """
        return session_id in self._sessions
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if session was deleted, False if it didn't exist
        """
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False
    
    def get_all_sessions(self) -> dict[str, QuotientState]:
        """
        Get all sessions.
        
        Returns:
            Dictionary mapping session_id to QuotientState
        """
        return self._sessions.copy()
