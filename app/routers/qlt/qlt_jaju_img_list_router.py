from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.qlt.qlt_jaju_img_list_service import QltJajuImgListService
from app.schemas.qlt.qlt_jaju_img_list_schema import QltJajuImgListResponse


router = APIRouter(
    prefix="/qlt/jaju-img",
    tags=["QLT - 자주검사 항목관리"],
)


@router.get("", response_model=QltJajuImgListResponse)
def get_qlt_jaju_img_list(
    itmCd: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    chnl_cd = (
        current_user.get("chnlCd")
        or current_user.get("CHNL_CD")
        or current_user.get("chnl_cd")
    )

    if not chnl_cd:
        raise HTTPException(status_code=401, detail="토큰에서 CHNL_CD를 찾을 수 없습니다.")

    return QltJajuImgListService.get_qlt_jaju_img_list(
        db=db,
        chnl_cd=chnl_cd,
        itm_cd=itmCd,
    )