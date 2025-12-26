"""Controller logic for quotient-based decision making."""

from uuid import uuid4

from qi_controller.models import (
    Decision,
    DecisionType,
    PolicyMode,
    QuotientState,
)


class QuotientController:
    """Implements the quotient-based controller logic."""
    
    def __init__(self, mode: PolicyMode = PolicyMode.SHADOW):
        """Initialize controller with a specific mode."""
        self.mode = mode
    
    def calculate_energy(self, resource_usage: list[float]) -> float:
        """
        Calculate energy as the sum of squares of resource usage.
        
        Args:
            resource_usage: List of resource usage values
            
        Returns:
            Sum of squares of all values
        """
        return sum(x * x for x in resource_usage)
    
    def calculate_delta_q(self, energy: float) -> float:
        """
        Calculate the change in quotient (ΔQ) based on energy.
        
        Simple implementation: ΔQ = -energy
        This means using resources decreases the quotient.
        
        Args:
            energy: Calculated energy value
            
        Returns:
            Delta Q value
        """
        return -energy
    
    def make_decision(
        self,
        state: QuotientState,
        resource_usage: list[float],
    ) -> Decision:
        """
        Make a control decision based on current state and resource usage.
        
        In shadow mode, always returns ALLOW.
        Future modes (enforce) would use Q value for actual decisions.
        
        Args:
            state: Current quotient state
            resource_usage: Resource usage vector
            
        Returns:
            Decision object with all relevant data
        """
        # Calculate energy from resource usage
        energy = self.calculate_energy(resource_usage)
        
        # Calculate ΔQ
        delta_q = self.calculate_delta_q(energy)
        
        # Update state
        state.update_quotient(delta_q)
        
        # Make decision based on mode
        if self.mode == PolicyMode.SHADOW:
            # Shadow mode always allows
            decision_type = DecisionType.ALLOW
        elif self.mode == PolicyMode.OFF:
            # Off mode always allows
            decision_type = DecisionType.ALLOW
        else:
            # ENFORCE mode not implemented yet, default to ALLOW
            decision_type = DecisionType.ALLOW
        
        # Create decision with run_id
        run_id = str(uuid4())
        
        return Decision(
            decision=decision_type,
            run_id=run_id,
            session_id=state.session_id,
            q_value=state.q,
            energy=energy,
            mode=self.mode,
        )
