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

from app.schemas.inaud.inaud_tmp_dtl_list_schema import (
    InaudTmpDtlListResponse,
)
from app.services.inaud.inaud_tmp_dtl_list_service import (
    InaudTmpDtlListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_발주 가입고"],
)


@router.get(
    "/tmp/detail/list",
    response_model=InaudTmpDtlListResponse,
    summary="발주 가입고 상세 조회",
    description=(
        "선택한 거래처와 조회기간을 기준으로 "
        "가입고 가능한 발주 품목 목록을 조회합니다."
    ),
)
def get_inaud_tmp_dtl_list(
    co_no: str = Query(
        ...,
        alias="coNo",
        min_length=1,
        max_length=50,
        description="거래처코드",
    ),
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
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudTmpDtlListResponse:
    """
    발주 가입고 상세 조회
    """

    try:
        return InaudTmpDtlListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            co_no=co_no,
            fm_dt=fm_dt,
            to_dt=to_dt,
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
                "발주 가입고 상세 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
