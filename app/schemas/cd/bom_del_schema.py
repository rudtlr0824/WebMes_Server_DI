from pydantic import BaseModel


class BomDeleteResponse(BaseModel):
    result: int
    message: str