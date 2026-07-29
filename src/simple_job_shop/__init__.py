from importlib.metadata import metadata

from .job_shop import Result, solve_flow_shop, solve_job_shop

_package_metadata = metadata(str(__package__))  # ruff: ignore[non-empty-init-module]
__version__ = _package_metadata["Version"]
__author__ = _package_metadata.get("Author-email", "")

__all__ = ["Result", "solve_flow_shop", "solve_job_shop"]
