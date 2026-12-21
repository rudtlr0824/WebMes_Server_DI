from pydantic import BaseModel


class EqDeleteResponse(BaseModel):
    result: int
    message: str