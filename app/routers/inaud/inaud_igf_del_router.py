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

from app.schemas.inaud.inaud_igf_del_schema import (
    InaudIgfDeleteResponse,
)
from app.services.inaud.inaud_igf_del_service import (
    InaudIgfDeleteService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_생산 불출"],
)


@router.delete(
    "/igf/{insrl_no}/{insrl_seq}",
    response_model=InaudIgfDeleteResponse,
    summary="생산불출 삭제",
    description=(
        "생산불출번호와 순번을 기준으로 등록된 "
        "생산불출 내역을 삭제합니다."
    ),
)
def delete_inaud_igf(
    insrl_no: str = Path(
        ...,
        min_length=1,
        max_length=15,
        description="생산불출번호",
    ),
    insrl_seq: Decimal = Path(
        ...,
        ge=1,
        le=99999,
        multiple_of=1,
        description="생산불출순번",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudIgfDeleteResponse:
    """
    생산불출 삭제
    """

    try:
        return InaudIgfDeleteService.delete(
            db=db,
            chnl_cd=current_user["chnlCd"],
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
                "생산불출 삭제 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
