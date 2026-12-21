from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_stk_dtl_list_schema import (
    InaudStkDtlListResponse,
)
from app.services.inaud.inaud_stk_dtl_list_service import (
    InaudStkDtlListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_현재고 현황"],
)


@router.get(
    "/stock/detail/list",
    response_model=InaudStkDtlListResponse,
    summary="현재고 수불내역 조회",
    description=(
        "현재고현황에서 선택한 품목과 창고를 기준으로 "
        "전월이월 및 수불내역을 조회합니다."
    ),
)
def get_inaud_stk_dtl_list(
    itm_cd: str = Query(
        ...,
        alias="itmCd",
        min_length=1,
        max_length=200,
        description="품목코드",
    ),
    loc_cd: str | None = Query(
        default=None,
        alias="locCd",
        min_length=1,
        max_length=50,
        description="창고/위치코드",
    ),
    fm_dt: str = Query(
        ...,
        alias="fmDt",
        min_length=6,
        max_length=6,
        pattern=r"^\d{6}$",
        description="조회 시작월 (YYYYMM)",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudStkDtlListResponse:
    """
    현재고 수불내역 조회
    """

    try:
        return InaudStkDtlListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            itm_cd=itm_cd,
            loc_cd=loc_cd,
            fm_dt=fm_dt,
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
                "현재고 수불내역 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
