from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.clt_bil_del_schema import CltBilDelReq, CltBilDelRes
from app.services.sal.clt_bil_del_service import CltBilDelService


router = APIRouter(prefix="/sal/clt/bil", tags=["SAL - 수금관리"])


@router.delete(
    "/delete",
    response_model=CltBilDelRes,
    summary="Delete Collection",
    description="기존 수금번호에 연결된 수금 디테일 전체와 수금 마스터를 하나의 트랜잭션으로 삭제합니다. 삭제된 수금번호는 재사용하지 않습니다.",
)
def delete_clt_bil(
    payload: CltBilDelReq,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CltBilDelRes:
    if not current_user.get("chnlCd") or not current_user.get("usrId"):
        raise HTTPException(status_code=401, detail="로그인 채널코드와 사용자 ID를 확인할 수 없습니다.")
    return CltBilDelService.delete_clt_bil(
        db=db, chnl_cd=current_user["chnlCd"], login_usr_id=current_user["usrId"], payload=payload,
    )
