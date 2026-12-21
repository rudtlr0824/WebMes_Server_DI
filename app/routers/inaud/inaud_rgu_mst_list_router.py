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

from app.schemas.inaud.inaud_rgu_mst_list_schema import (
    InaudRguMstListResponse,
)
from app.services.inaud.inaud_rgu_mst_list_service import (
    InaudRguMstListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_발주 정입고"],
)


@router.get(
    "/rgu/mast/list",
    response_model=InaudRguMstListResponse,
    summary="발주 정입고 거래처 조회",
    description=(
        "검사 완료된 가입고 건 중 정입고 가능한 건이 존재하는 "
        "거래처를 조회합니다."
    ),
)
def get_inaud_rgu_mst_list(
    fm_dt: date = Query(
        ...,
        alias="fmDt",
        description="가입고 조회 시작일 (YYYY-MM-DD)",
    ),
    to_dt: date = Query(
        ...,
        alias="toDt",
        description="가입고 조회 종료일 (YYYY-MM-DD)",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudRguMstListResponse:
    """
    발주 정입고 거래처 조회
    """

    try:
        return InaudRguMstListService.get_list(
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
                "발주 정입고 거래처 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
