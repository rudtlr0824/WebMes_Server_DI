from typing import Optional

from pydantic import BaseModel, Field


class CdItmImgResponse(BaseModel):
    itmCd: str = Field(..., description="품목코드")
    img: Optional[str] = Field(
        None,
        description="품목 이미지(Base64 인코딩 문자열)",
    )
    chnlCd: str = Field(..., description="채널코드")
