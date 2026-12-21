from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.cd_itm_img_del_schema import CdItmImgDelResponse
from app.services.cd.cd_itm_img_del_service import CdItmImgDelService


router = APIRouter(
    prefix="/cd/item/image",
    tags=["Code - 품목마스터관리"],
)


@router.delete(
    "/{itm_cd}",
    response_model=CdItmImgDelResponse,
    summary="품목 이미지 삭제",
    description="품목마스터에 등록된 품목 이미지를 삭제합니다.",
)
def delete_item_image(
    itm_cd: str = Path(..., description="품목코드"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return CdItmImgDelService.delete_item_image(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
    )
