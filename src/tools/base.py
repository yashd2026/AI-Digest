from abc import ABC, abstractmethod
from typing import List
from ..models.item import IngestedItem

class SourceAdapter(ABC):
    name: str

    @abstractmethod
    def fetch_items(self, hours: int) -> List[IngestedItem]:
        """Fetch items from the last N hours"""
        pass
