from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.cd_itm_call_schema import CdItmCallResponse
from app.services.cd.cd_itm_call_service import CdItmCallService

router = APIRouter(
    prefix="/cd/itm-call",
    tags=["Code - 콤보조회"]
)


@router.get(
    "",
    response_model=CdItmCallResponse,
    summary="Get Item Combo List"
)
def get_cd_itm_call(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    chnl_cd = current_user.get("chnlCd")
    if not chnl_cd:
        raise HTTPException(status_code=401, detail="chnlCd 정보가 없습니다.")

    return CdItmCallService.get_cd_itm_call(
        db=db,
        chnl_cd=chnl_cd,
    )