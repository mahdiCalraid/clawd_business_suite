from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class AgentAdapter(ABC):
    @abstractmethod
    def start_session(self, prompt: str, matter_dir: str, model: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        raise NotImplementedError

