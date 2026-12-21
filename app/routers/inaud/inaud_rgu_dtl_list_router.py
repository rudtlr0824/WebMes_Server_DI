from datetime import date

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_rgu_dtl_list_schema import (
    InaudRguDtlListResponse,
)
from app.services.inaud.inaud_rgu_dtl_list_service import (
    InaudRguDtlListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_발주 정입고"],
)


@router.get(
    "/rgu/detail/list",
    response_model=InaudRguDtlListResponse,
    summary="발주 정입고 상세 조회",
    description=(
        "조회기간과 거래처를 기준으로 검사 완료된 가입고 데이터 중 "
        "아직 정입고 가능한 잔량이 존재하는 발주 품목 상세를 조회합니다. "
        "거래처를 선택하지 않으면 전체 거래처를 조회합니다."
    ),
)
def get_inaud_rgu_dtl_list(
    fm_dt: date = Query(
        ...,
        alias="fmDt",
        description="발주 조회 시작일 (YYYY-MM-DD)",
    ),
    to_dt: date = Query(
        ...,
        alias="toDt",
        description="발주 조회 종료일 (YYYY-MM-DD)",
    ),
    co_cd: str | None = Query(
        default=None,
        alias="coCd",
        max_length=20,
        description="거래처코드 (미입력 시 전체)",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudRguDtlListResponse:
    """
    발주 정입고 상세 조회
    """

    try:
        return InaudRguDtlListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
            co_cd=co_cd,
        )

    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "로그인 정보에서 채널코드를 확인할 수 없습니다. "
                "다시 로그인해 주세요."
            ),
        ) from exc

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "발주 정입고 상세 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
