from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.cd_itm_img_ins_schema import CdItmImgInsResponse
from app.services.cd.cd_itm_img_ins_service import CdItmImgInsService


router = APIRouter(
    prefix="/cd/item/image",
    tags=["Code - 품목마스터관리"],
)


@router.post(
    "",
    response_model=CdItmImgInsResponse,
    summary="품목 이미지 추가",
    description="품목마스터 품목 이미지를 등록합니다.",
)
async def insert_item_image(
    itm_cd: str = Form(..., description="품목코드"),
    img: UploadFile = File(..., description="품목 이미지 파일"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    img_bytes = await img.read()

    return CdItmImgInsService.insert_item_image(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        itm_cd=itm_cd,
        img=img_bytes,
    )
