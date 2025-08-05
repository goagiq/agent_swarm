from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging


class BaseAgent(ABC):
    """Base class for all agents in the receipt processing swarm."""
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"agent.{name}")
        
    @abstractmethod
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process the input data and return results."""
        pass
    
    def log_info(self, message: str):
        """Log information message."""
        self.logger.info(f"[{self.name}] {message}")
    
    def log_error(self, message: str, error: Optional[Exception] = None):
        """Log error message."""
        if error:
            self.logger.error(f"[{self.name}] {message}: {str(error)}")
        else:
            self.logger.error(f"[{self.name}] {message}")
    
    def log_warning(self, message: str):
        """Log warning message."""
        self.logger.warning(f"[{self.name}] {message}") 