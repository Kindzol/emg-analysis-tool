"""Shared utilities for interactive plot construction."""

import numpy as np
import pyqtgraph as pg


def _add_active_regions(plot_item, samples, active_trimmed):
    """Add red background regions for trimmed active EMG periods."""
    diff = np.diff(np.pad(active_trimmed.astype(int), (1, 1), 'constant'))
    starts = np.where(diff == 1)[0]
    ends = np.where(diff == -1)[0]

    for s, e in zip(starts, ends):
        if s < len(samples) and e <= len(samples):
            x_start = samples[s]
            x_end = samples[min(e - 1, len(samples) - 1)]
            region = pg.LinearRegionItem(
                values=[x_start, x_end],
                orientation=pg.LinearRegionItem.Vertical,
                brush=pg.mkBrush(255, 0, 0, 50),
                pen=pg.mkPen(color=(255, 0, 0, 100), width=0.5),
                movable=False
            )
            plot_item.addItem(region)