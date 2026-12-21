from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.itm_dtl_schema import ItmDtlResponse
from app.services.cd.itm_dtl_service import ItmDtlService

router = APIRouter(
    prefix="/cd/item",
    tags=["Code - 품목마스터관리"],
)


@router.get("/detail/{itm_cd}", response_model=ItmDtlResponse)
def get_item_detail(
    itm_cd: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = ItmDtlService.get_item_detail(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="조회된 품목이 없습니다."
        )

    return result