from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_igf_ins_schema import (
    InaudIgfInsertRequest,
    InaudIgfInsertResponse,
)
from app.services.inaud.inaud_igf_ins_service import (
    InaudIgfInsertService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_생산 불출"],
)


@router.post(
    "/igf",
    response_model=InaudIgfInsertResponse,
    summary="생산불출 추가",
    description=(
        "작업지시에 대한 생산불출 마스터 및 상세 내역을 등록합니다. "
        "채널코드와 등록·수정 사용자는 로그인 정보에서 가져옵니다."
    ),
)
def insert_inaud_igf(
    req: InaudIgfInsertRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudIgfInsertResponse:
    """
    생산불출 추가
    """

    try:
        return InaudIgfInsertService.insert(
            db=db,
            chnl_cd=current_user["chnlCd"],
            usr_id=current_user["usrId"],
            req=req,
        )

    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "로그인 정보에서 채널코드 또는 사용자 ID를 "
                "확인할 수 없습니다. 다시 로그인해 주세요."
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
                "생산불출 등록 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
