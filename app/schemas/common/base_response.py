from typing import Generic, TypeVar, Optional, List
from pydantic import BaseModel

T = TypeVar("T")

class BaseResponse(BaseModel, Generic[T]):
    rtn_cd: str = "OK"
    rtn_msg: str = "SUCCESS"
    data: Optional[List[T]] = None
