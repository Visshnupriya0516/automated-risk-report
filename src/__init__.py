"""
src package
-----------

This package provides modules for:
- Data ingestion (including SP500)
- Data processing
- Risk metric calculations
- Report generation
- Visualization

Main entry point: src.main
"""

# Expose key modules for easier imports
from . import (
    utils,
    data_ingestion,
    data_ingestion_sp500,
    data_processing,
    risk_metrics,
    visualization,
    report_generator,
    main,
)

__all__ = [
    "utils",
    "data_ingestion",
    "data_ingestion_sp500",
    "data_processing",
    "risk_metrics",
    "visualization",
    "report_generator",
    "main",
]
