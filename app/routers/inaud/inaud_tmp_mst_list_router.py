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

from app.schemas.inaud.inaud_tmp_mst_list_schema import (
    InaudTmpMstListResponse,
)
from app.services.inaud.inaud_tmp_mst_list_service import (
    InaudTmpMstListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_발주 가입고"],
)


@router.get(
    "/tmp/mast/list",
    response_model=InaudTmpMstListResponse,
    summary="발주 가입고 거래처 조회",
    description=(
        "조회기간 내 추가 가입고가 가능한 발주를 보유한 "
        "거래처 목록을 조회합니다."
    ),
)
def get_inaud_tmp_mst_list(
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
) -> InaudTmpMstListResponse:
    """
    발주 가입고 거래처 조회
    """

    try:
        return InaudTmpMstListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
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
                "발주 가입고 거래처 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
