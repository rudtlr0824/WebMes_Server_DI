from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.clt_bil_dtl_schema import CltBilDtlResponse
from app.services.sal.clt_bil_dtl_service import CltBilDtlService


router = APIRouter(prefix="/sal/clt/bil", tags=["SAL - 수금관리"])


@router.get(
    "/detail/{cltBilNo}",
    response_model=CltBilDtlResponse,
    summary="Get Collection Detail",
    description="기존 수금번호에 해당하는 수금 마스터 정보와 수주별 수금 적용 내역, 누적수금액 및 수정 가능 금액을 조회합니다.",
    responses={404: {"description": "수금 마스터 조회 결과 없음"}},
)
def clt_bil_detail(
    clt_bil_no: str = Path(..., alias="cltBilNo", min_length=1, max_length=20, description="기존 수금번호. 예: AP261019-0001"),
    area_cd: str = Query(..., alias="areaCd", min_length=1, max_length=20, description="영업지역코드. 예: 100"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CltBilDtlResponse:
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 정보에서 채널코드를 확인할 수 없습니다.")
    try:
        result = CltBilDtlService.get_detail(
            db=db, chnl_cd=current_user["chnlCd"], area_cd=area_cd, clt_bil_no=clt_bil_no,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if result is None:
        raise HTTPException(status_code=404, detail="Collection master not found.")
    return result
