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

from app.schemas.inaud.inaud_out_hist_schema import (
    InaudOutHistResponse,
)
from app.services.inaud.inaud_out_hist_service import (
    InaudOutHistService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_출고 현황"],
)


@router.get(
    "/out/history",
    response_model=InaudOutHistResponse,
    summary="출고현황 조회",
    description=(
        "조회기간, 거래처 및 수불유형을 기준으로 출고 처리된 수불 내역을 "
        "조회합니다. 거래처를 선택하지 않으면 전체 거래처를 조회하며, "
        "수불유형을 선택하지 않으면 I로 시작하는 전체 출고 수불유형을 조회합니다."
    ),
)
def get_inaud_out_history(
    fm_dt: date = Query(
        ...,
        alias="fmDt",
        description="조회 시작일 (YYYY-MM-DD)",
    ),
    to_dt: date = Query(
        ...,
        alias="toDt",
        description="조회 종료일 (YYYY-MM-DD)",
    ),
    co_cd: str | None = Query(
        default=None,
        alias="coCd",
        max_length=50,
        description="거래처코드 (미입력 시 전체)",
    ),
    inaud_cd: str | None = Query(
        default=None,
        alias="inaudCd",
        max_length=10,
        description="출고 수불유형 (미입력 시 I 계열 전체)",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudOutHistResponse:
    """
    출고현황 조회
    """

    try:
        return InaudOutHistService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
            co_cd=co_cd,
            inaud_cd=inaud_cd,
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
                "출고현황 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
