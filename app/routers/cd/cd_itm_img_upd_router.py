from fastapi import APIRouter, Depends, File, Path, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.cd_itm_img_upd_schema import CdItmImgUpdResponse
from app.services.cd.cd_itm_img_upd_service import CdItmImgUpdService


router = APIRouter(
    prefix="/cd/item/image",
    tags=["Code - 품목마스터관리"],
)


@router.put(
    "/{itm_cd}",
    response_model=CdItmImgUpdResponse,
    summary="품목 이미지 수정",
    description="품목마스터에 등록된 품목 이미지를 수정합니다.",
)
async def update_item_image(
    itm_cd: str = Path(..., description="품목코드"),
    img: UploadFile = File(..., description="수정할 품목 이미지 파일"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    img_bytes = await img.read()

    return CdItmImgUpdService.update_item_image(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        itm_cd=itm_cd,
        img=img_bytes,
    )
