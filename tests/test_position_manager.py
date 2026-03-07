"""Unit tests for position manager"""

import pytest

from strategy.core.gmm_detector import GMMStateDetector
from strategy.core.position_manager import PositionManager


@pytest.fixture
def position_manager():
    """Create position manager instance"""
    base_positions = {
        GMMStateDetector.STATE_TREND: 0.7,
        GMMStateDetector.STATE_OSCILLATION: 0.3,
        GMMStateDetector.STATE_RISK: 0.1,
    }
    return PositionManager(
        base_positions=base_positions,
        max_change_per_day=0.2,
        smoothing=True,
    )


class TestPositionManager:
    """Test cases for PositionManager"""

    def test_initialization(self, position_manager):
        """Test position manager initialization"""
        assert position_manager.max_change_per_day == 0.2
        assert position_manager.smoothing is True
        assert position_manager.current_position == 0.0
        assert position_manager.previous_target is None

        base_pos = position_manager.base_positions
        assert base_pos[GMMStateDetector.STATE_TREND] == 0.7
        assert base_pos[GMMStateDetector.STATE_OSCILLATION] == 0.3
        assert base_pos[GMMStateDetector.STATE_RISK] == 0.1

    def test_calculate_target_position(self, position_manager):
        """Test target position calculation"""
        # Equal probabilities
        state_probs = {
            GMMStateDetector.STATE_TREND: 0.33,
            GMMStateDetector.STATE_OSCILLATION: 0.33,
            GMMStateDetector.STATE_RISK: 0.34,
        }

        target = position_manager.calculate_target_position(state_probs)

        # Expected: 0.33*0.7 + 0.33*0.3 + 0.34*0.1 = 0.364
        expected = 0.33 * 0.7 + 0.33 * 0.3 + 0.34 * 0.1
        assert abs(target - expected) < 0.01

    def test_calculate_target_position_full_trend(self, position_manager):
        """Test target position with 100% trend probability"""
        state_probs = {
            GMMStateDetector.STATE_TREND: 1.0,
            GMMStateDetector.STATE_OSCILLATION: 0.0,
            GMMStateDetector.STATE_RISK: 0.0,
        }

        target = position_manager.calculate_target_position(state_probs)

        assert target == 0.7  # Full trend position

    def test_calculate_target_position_clamping(self, position_manager):
        """Test target position clamping to valid range"""
        # Test with extreme values that would exceed 1.0
        base_positions = {
            GMMStateDetector.STATE_TREND: 1.5,
            GMMStateDetector.STATE_OSCILLATION: 0.0,
            GMMStateDetector.STATE_RISK: 0.0,
        }
        pm = PositionManager(base_positions=base_positions)

        state_probs = {GMMStateDetector.STATE_TREND: 1.0}
        target = pm.calculate_target_position(state_probs)

        assert target == 1.0  # Clamped to max

    def test_apply_smoothing(self, position_manager):
        """Test position smoothing"""
        position_manager.previous_target = 0.5

        # Large increase should be limited
        target = 0.9
        smoothed = position_manager.apply_smoothing(target)

        # Max change is 0.2, so should be 0.5 + 0.2 = 0.7
        assert smoothed == 0.7

    def test_apply_smoothing_decrease(self, position_manager):
        """Test position smoothing for decreases"""
        position_manager.previous_target = 0.5

        # Large decrease should be limited
        target = 0.1
        smoothed = position_manager.apply_smoothing(target)

        # Max change is 0.2, so should be 0.5 - 0.2 = 0.3
        assert smoothed == 0.3

    def test_apply_smoothing_no_previous(self, position_manager):
        """Test smoothing when no previous target exists"""
        target = 0.8
        smoothed = position_manager.apply_smoothing(target)

        assert smoothed == 0.8  # No smoothing applied

    def test_update_position(self, position_manager):
        """Test position update"""
        target = 0.6
        final = position_manager.update_position(target)

        assert final == 0.6
        assert position_manager.current_position == 0.6
        assert position_manager.previous_target == 0.6

    def test_update_position_with_smoothing(self, position_manager):
        """Test position update with smoothing enabled"""
        # First update
        position_manager.update_position(0.5)

        # Second update with large change
        final = position_manager.update_position(0.9)

        # Should be smoothed to 0.5 + 0.2 = 0.7
        assert final == 0.7
        assert position_manager.current_position == 0.7

    def test_calculate_trade_size_buy(self, position_manager):
        """Test trade size calculation for buying"""
        target_position = 0.5
        current_equity = 100000
        current_price = 100
        current_shares = 0

        trade_size = position_manager.calculate_trade_size(
            target_position, current_equity, current_price, current_shares
        )

        # Target value: 100000 * 0.5 = 50000
        # Target shares: 50000 / 100 = 500
        assert trade_size == 500

    def test_calculate_trade_size_sell(self, position_manager):
        """Test trade size calculation for selling"""
        target_position = 0.0
        current_equity = 100000
        current_price = 100
        current_shares = 500

        trade_size = position_manager.calculate_trade_size(
            target_position, current_equity, current_price, current_shares
        )

        # Target shares: 0
        # Trade: 0 - 500 = -500 (sell all)
        assert trade_size == -500

    def test_calculate_trade_size_zero_price(self, position_manager):
        """Test trade size with zero price"""
        trade_size = position_manager.calculate_trade_size(
            target_position=0.5,
            current_equity=100000,
            current_price=0,
            current_shares=0,
        )

        assert trade_size == 0

    def test_get_position_for_state_probs(self, position_manager):
        """Test getting position for state probabilities"""
        state_probs = {
            GMMStateDetector.STATE_TREND: 1.0,
            GMMStateDetector.STATE_OSCILLATION: 0.0,
            GMMStateDetector.STATE_RISK: 0.0,
        }

        position = position_manager.get_position_for_state_probs(state_probs)

        assert position == 0.7
        assert position_manager.current_position == 0.7

    def test_reset(self, position_manager):
        """Test reset functionality"""
        position_manager.update_position(0.5)
        assert position_manager.current_position == 0.5

        position_manager.reset()
        assert position_manager.current_position == 0.0
        assert position_manager.previous_target is None

    def test_set_base_positions(self, position_manager):
        """Test setting base positions"""
        new_positions = {
            GMMStateDetector.STATE_TREND: 0.8,
            GMMStateDetector.STATE_OSCILLATION: 0.4,
            GMMStateDetector.STATE_RISK: 0.0,
        }

        position_manager.set_base_positions(new_positions)

        assert position_manager.base_positions == new_positions

    def test_get_base_positions(self, position_manager):
        """Test getting base positions"""
        base_pos = position_manager.get_base_positions()

        assert base_pos[GMMStateDetector.STATE_TREND] == 0.7
        assert base_pos[GMMStateDetector.STATE_OSCILLATION] == 0.3
        assert base_pos[GMMStateDetector.STATE_RISK] == 0.1

    def test_get_position_info(self, position_manager):
        """Test getting position info"""
        position_manager.update_position(0.5)

        info = position_manager.get_position_info()

        assert info["current_position"] == 0.5
        assert info["previous_target"] == 0.5
        assert info["smoothing"] is True
        assert info["max_change_per_day"] == 0.2
        assert GMMStateDetector.STATE_TREND in info["base_positions"]

    def test_default_base_positions(self):
        """Test default base positions when none provided"""
        pm = PositionManager()

        assert GMMStateDetector.STATE_TREND in pm.base_positions
        assert GMMStateDetector.STATE_OSCILLATION in pm.base_positions
        assert GMMStateDetector.STATE_RISK in pm.base_positions

    def test_smoothing_disabled(self):
        """Test with smoothing disabled"""
        pm = PositionManager(
            max_change_per_day=0.2,
            smoothing=False,
        )

        pm.update_position(0.5)
        final = pm.update_position(0.9)

        # Should not be smoothed
        assert final == 0.9
