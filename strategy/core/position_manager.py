"""Position Manager for dynamic position sizing based on GMM states"""

from typing import Dict, Optional

import numpy as np

from strategy.core.gmm_detector import GMMStateDetector


class PositionManager:
    """Manages position sizing based on market state probabilities"""

    def __init__(
        self,
        base_positions: Optional[Dict[str, float]] = None,
        max_change_per_day: float = 0.2,
        smoothing: bool = True,
    ):
        """Initialize position manager

        Args:
            base_positions: Dictionary mapping state labels to base position sizes
                           e.g., {"trend": 0.7, "oscillation": 0.3, "risk": 0.1}
            max_change_per_day: Maximum position change per day (0-1)
            smoothing: Whether to enable position smoothing
        """
        self.base_positions = base_positions or {
            GMMStateDetector.STATE_TREND: 0.7,
            GMMStateDetector.STATE_OSCILLATION: 0.3,
            GMMStateDetector.STATE_RISK: 0.1,
        }
        self.max_change_per_day = max_change_per_day
        self.smoothing = smoothing

        self.current_position: float = 0.0
        self.previous_target: Optional[float] = None

    def calculate_target_position(
        self,
        state_probs: Dict[str, float],
    ) -> float:
        """Calculate target position based on state probabilities

        Args:
            state_probs: Dictionary mapping state labels to probabilities
                        e.g., {"trend": 0.6, "oscillation": 0.3, "risk": 0.1}

        Returns:
            Target position size (0-1)
        """
        target = 0.0

        for state, prob in state_probs.items():
            base_pos = self.base_positions.get(state, 0.0)
            target += prob * base_pos

        # Clamp to valid range
        target = max(0.0, min(1.0, target))

        return target

    def apply_smoothing(self, target: float) -> float:
        """Apply position smoothing to limit daily changes

        Args:
            target: Raw target position

        Returns:
            Smoothed target position
        """
        if not self.smoothing or self.previous_target is None:
            return target

        # Calculate maximum allowed change
        max_change = self.max_change_per_day

        # Limit the change
        change = target - self.previous_target
        if abs(change) > max_change:
            change = max_change if change > 0 else -max_change

        smoothed = self.previous_target + change
        return max(0.0, min(1.0, smoothed))

    def update_position(self, target: float) -> float:
        """Update current position with smoothing

        Args:
            target: Target position size (0-1)

        Returns:
            Final position after smoothing
        """
        # Apply smoothing if enabled
        if self.smoothing:
            final_target = self.apply_smoothing(target)
        else:
            final_target = target

        # Update state
        self.previous_target = final_target
        self.current_position = final_target

        return final_target

    def calculate_trade_size(
        self,
        target_position: float,
        current_equity: float,
        current_price: float,
        current_shares: int,
    ) -> int:
        """Calculate number of shares to trade

        Args:
            target_position: Target position size (0-1)
            current_equity: Current portfolio equity
            current_price: Current stock price
            current_shares: Current number of shares held

        Returns:
            Number of shares to buy (positive) or sell (negative)
        """
        if current_price <= 0:
            return 0

        # Calculate target shares
        target_value = current_equity * target_position
        target_shares = int(target_value / current_price)

        # Calculate trade size
        trade_shares = target_shares - current_shares

        return trade_shares

    def get_position_for_state_probs(
        self,
        state_probs: Dict[str, float],
    ) -> float:
        """Get position for given state probabilities (with smoothing)

        Args:
            state_probs: Dictionary mapping state labels to probabilities

        Returns:
            Final position size after smoothing
        """
        target = self.calculate_target_position(state_probs)
        return self.update_position(target)

    def reset(self) -> None:
        """Reset position manager state"""
        self.current_position = 0.0
        self.previous_target = None

    def set_base_positions(self, base_positions: Dict[str, float]) -> None:
        """Update base positions configuration

        Args:
            base_positions: New base positions dictionary
        """
        self.base_positions = base_positions.copy()

    def get_base_positions(self) -> Dict[str, float]:
        """Get current base positions configuration

        Returns:
            Base positions dictionary
        """
        return self.base_positions.copy()

    def get_position_info(self) -> Dict:
        """Get current position information

        Returns:
            Dictionary with position info
        """
        return {
            "current_position": self.current_position,
            "previous_target": self.previous_target,
            "smoothing": self.smoothing,
            "max_change_per_day": self.max_change_per_day,
            "base_positions": self.base_positions.copy(),
        }
