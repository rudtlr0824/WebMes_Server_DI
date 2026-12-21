from pydantic import BaseModel


class RoutDeleteResponse(BaseModel):
    result: int
    message: str