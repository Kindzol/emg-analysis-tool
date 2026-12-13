"""Qt views exposed by the EMG analysis application."""

from .start_view import StartView
from .single_view import SingleView
from .compare_view import CompareView
from .fatigue_view import FatigueView

__all__ = ["StartView", "SingleView", "CompareView", "FatigueView"]