from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from app.core.logging import logger

class SDMSTAWSILTechException(Exception):
    def __init__(self, message: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class ENTITYNotFoundException(SDMSTAWSILTechException):
    def __init__(self, entity_name: str):
        message = f"{entity_name} not found."
        super().__init__(message, status.HTTP_404_NOT_FOUND)

def register_exception_handlers(app: FastAPI):
    @app.exception_handler(SDMSTAWSILTechException)
    async def sdmstawsiltech_exception_handler(request: Request, exc: SDMSTAWSILTechException):
        logger.error(f"SDMSTAWSILTechException: {exc.message}")
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
        )
