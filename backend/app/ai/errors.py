"""Safe, machine-readable framework/provider failures."""
from fastapi import HTTPException


class GenerationError(HTTPException):
    def __init__(self, code: str, detail: str, status_code: int = 503):
        self.code = code
        super().__init__(status_code=status_code, detail=detail)
