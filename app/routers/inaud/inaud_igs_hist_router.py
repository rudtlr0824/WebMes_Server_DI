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

from app.schemas.inaud.inaud_igs_hist_schema import (
    InaudIgsHistResponse,
)
from app.services.inaud.inaud_igs_hist_service import (
    InaudIgsHistService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_판매 등록"],
)


@router.get(
    "/igs/history",
    response_model=InaudIgsHistResponse,
    summary="판매등록 이력 조회",
    description=(
        "조회기간 및 거래처를 기준으로 판매등록 완료된 수불 내역을 조회합니다. "
        "거래처코드가 없으면 전체 거래처를 조회합니다."
    ),
)
def get_inaud_igs_history(
    fm_dt: date = Query(..., alias="fmDt", description="조회 시작일"),
    to_dt: date = Query(..., alias="toDt", description="조회 종료일"),
    co_no: str | None = Query(
        default=None,
        alias="coNo",
        max_length=50,
        description="거래처코드. 미입력 시 전체 거래처 조회",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudIgsHistResponse:
    """
    판매등록 이력 조회
    """

    try:
        return InaudIgsHistService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
            co_no=co_no,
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
                "판매등록 이력 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
