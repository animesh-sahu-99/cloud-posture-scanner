from abc import ABC, abstractmethod
from app.storage.models import CISResult


class CISCheck(ABC):
    """Base class for all CIS AWS Benchmark checks."""

    check_id: str
    title: str

    @abstractmethod
    def run(self) -> list[CISResult]:
        """Execute the check and return a list of CISResult objects."""
        ...
