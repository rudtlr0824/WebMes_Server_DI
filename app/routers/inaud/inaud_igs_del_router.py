from decimal import Decimal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_igs_del_schema import (
    InaudIgsDeleteResponse,
)
from app.services.inaud.inaud_igs_del_service import (
    InaudIgsDeleteService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_판매 등록"],
)


@router.delete(
    "/igs/{sl_ord_no}/{sl_ord_seq}",
    response_model=InaudIgsDeleteResponse,
    summary="판매등록 내역 삭제",
    description=(
        "판매등록번호와 순번을 기준으로 판매등록 내역 및 "
        "연결된 수불 상세내역을 삭제합니다."
    ),
)
def delete_inaud_igs(
    sl_ord_no: str = Path(
        ...,
        min_length=1,
        max_length=50,
        description="판매등록번호",
    ),
    sl_ord_seq: Decimal = Path(
        ...,
        ge=1,
        le=999,
        multiple_of=1,
        description="판매등록순번",
    ),
    insrl_no: str = Query(
        ...,
        alias="insrlNo",
        min_length=1,
        max_length=15,
        description="연결된 수불번호",
    ),
    insrl_seq: Decimal = Query(
        ...,
        alias="insrlSeq",
        ge=1,
        le=99999,
        multiple_of=1,
        description="연결된 수불순번",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudIgsDeleteResponse:
    """
    판매등록 내역 삭제
    """

    try:
        return InaudIgsDeleteService.delete(
            db=db,
            chnl_cd=current_user["chnlCd"],
            sl_ord_no=sl_ord_no,
            sl_ord_seq=sl_ord_seq,
            insrl_no=insrl_no,
            insrl_seq=insrl_seq,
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
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "판매등록 내역 삭제 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
