from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.mold_del_service import MoldDeleteService
from app.schemas.cd.mold_del_schema import (
    MoldDeleteRequest,
    MoldDeleteResponse,
)

router = APIRouter(
    prefix="/cd/mold",
    tags=["Code - 금형코드관리"],
)


@router.delete("", response_model=MoldDeleteResponse)
def delete_mold(
    payload: MoldDeleteRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return MoldDeleteService.delete_mold(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )