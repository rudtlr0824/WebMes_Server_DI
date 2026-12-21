from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.cd_itm_img_schema import CdItmImgResponse
from app.services.cd.cd_itm_img_service import CdItmImgService


router = APIRouter(
    prefix="/cd/item/image",
    tags=["Code - 품목마스터관리"],
)


@router.get(
    "/{itm_cd}",
    response_model=CdItmImgResponse,
    summary="품목 이미지 조회",
    description="선택한 품목에 등록된 이미지를 조회합니다.",
)
def get_item_image(
    itm_cd: str = Path(..., description="품목코드"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = CdItmImgService.get_item_image(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="조회된 품목 이미지가 없습니다."
        )

    return result
