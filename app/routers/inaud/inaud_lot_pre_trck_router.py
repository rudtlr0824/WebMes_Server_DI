from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_lot_pre_trck_schema import (
    InaudLotPreTrckResponse,
)
from app.services.inaud.inaud_lot_pre_trck_service import (
    InaudLotPreTrckService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_LOT 정추적"],
)


@router.get(
    "/lot/pre-track",
    response_model=InaudLotPreTrckResponse,
    summary="LOT 정추적 수주정보 조회",
    description=(
        "작업지시 기준일자 이후의 LOT 정보를 기준으로 연결된 수주번호와 "
        "거래처명을 조회합니다. 동일 수주번호가 여러 LOT에 연결되어 있어도 "
        "수주번호와 거래처명 기준으로 중복 없이 반환합니다."
    ),
)
def get_inaud_lot_pre_trck(
    prod_pln_dt: str = Query(
        ...,
        alias="prodPlnDt",
        min_length=8,
        max_length=8,
        pattern=r"^\d{8}$",
        description=(
            "작업지시 기준일자 (YYYYMMDD). 해당 일자보다 이후의 생산계획 건을 조회합니다."
        ),
        examples=["20260903"],
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudLotPreTrckResponse:
    """
    LOT 정추적 수주정보 조회
    """

    try:
        return InaudLotPreTrckService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            prod_pln_dt=prod_pln_dt,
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
                "LOT 정추적 수주정보 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
