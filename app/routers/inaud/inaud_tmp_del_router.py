from decimal import Decimal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_tmp_del_schema import (
    InaudTmpDeleteResponse,
)
from app.services.inaud.inaud_tmp_del_service import (
    InaudTmpDeleteService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_발주 가입고"],
)


@router.delete(
    "/tmp/{inaud_tmp_no}/{inaud_tmp_seq}",
    response_model=InaudTmpDeleteResponse,
    summary="발주 가입고 내역 삭제",
    description=(
        "가입고번호와 순번을 기준으로 등록된 발주 가입고 내역을 삭제합니다. "
        "기존 삭제 Trigger의 업무 처리 중 발생한 오류가 반환될 수 있습니다."
    ),
)
def delete_inaud_tmp(
    inaud_tmp_no: str = Path(
        ...,
        min_length=1,
        max_length=20,
        description="가입고번호",
    ),
    inaud_tmp_seq: Decimal = Path(
        ...,
        ge=1,
        le=99999,
        multiple_of=1,
        description="가입고순번",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudTmpDeleteResponse:
    """
    발주 가입고 내역 삭제
    """

    try:
        return InaudTmpDeleteService.delete(
            db=db,
            chnl_cd=current_user["chnlCd"],
            inaud_tmp_no=inaud_tmp_no,
            inaud_tmp_seq=inaud_tmp_seq,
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
                "발주 가입고 내역 삭제 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
