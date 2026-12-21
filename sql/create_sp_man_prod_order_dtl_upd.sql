USE [KSTD];
GO

CREATE OR ALTER PROCEDURE dbo.SP_MAN_PROD_ORDER_DTL_UPD
      @CHNL_CD      VARCHAR(50)
    , @LOT_DIV_NO   VARCHAR(50)
    , @LOT_DIV_SEQ  INT
    , @ITM_CD       VARCHAR(50)
    , @LOT_DIV_QTY  NUMERIC(18, 3)
    , @MM_RMK       VARCHAR(500)
    , @MAKE_END_DT  DATETIME
    , @PROD_PLN_DT  DATETIME
    , @DY_NGT_FLG   VARCHAR(1) = NULL
    , @WRK_MAN_CD   VARCHAR(20)
    , @UPD_USR_ID   VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @TARGET_FOUND BIT = 0;
    DECLARE @ORD_NO VARCHAR(50);
    DECLARE @ORD_SEQ INT;
    DECLARE @CURRENT_ITM_CD VARCHAR(50);
    DECLARE @RTN_MSG NVARCHAR(500);

    BEGIN TRY
        BEGIN TRANSACTION;

        /*
            XLOCK은 검증부터 수정 완료까지 작업지시 행을 보호한다.
            실적 등록 프로시저가 기준행을 조회하는 동안에도 수정과 경합하지 않게 한다.
        */
        SELECT
              @TARGET_FOUND = 1
            , @ORD_NO = L.ORD_NO
            , @ORD_SEQ = L.ORD_SEQ
            , @CURRENT_ITM_CD = L.ITM_CD
          FROM dbo.TB_PROD_LOT_DIV AS L WITH (XLOCK, HOLDLOCK)
         WHERE L.CHNL_CD = @CHNL_CD
           AND L.LOT_DIV_NO = @LOT_DIV_NO
           AND L.LOT_DIV_SEQ = @LOT_DIV_SEQ;

        IF @TARGET_FOUND = 0
            SET @RTN_MSG = N'수정 대상 작업지시가 없습니다.';
        ELSE IF @ORD_NO IS NULL OR @ORD_SEQ IS NULL
            SET @RTN_MSG = N'주문생산 작업지시만 수정할 수 있습니다.';
        ELSE IF @DY_NGT_FLG IS NOT NULL
             AND @DY_NGT_FLG COLLATE Latin1_General_100_BIN2 NOT IN ('D', 'N')
            SET @RTN_MSG = N'주야간구분은 D 또는 N만 입력할 수 있습니다.';
        ELSE IF ISNULL(@LOT_DIV_QTY, 0) <= 0
            SET @RTN_MSG = N'작업지시수량은 0보다 커야 합니다.';
        ELSE IF ISNULL(@ITM_CD, '') <> ISNULL(@CURRENT_ITM_CD, '')
            SET @RTN_MSG = N'품목 변경은 공정 라우팅 불일치 위험으로 허용되지 않습니다.';

        /* 주문생산 원본 수주 마스터/디테일 연결 유효성 확인 */
        IF @RTN_MSG IS NULL
           AND NOT EXISTS
           (
               SELECT 1
                 FROM dbo.TB_SL_RLSE AS M WITH (UPDLOCK, HOLDLOCK)
                 JOIN dbo.TB_SL_RLSE_DTL AS D WITH (UPDLOCK, HOLDLOCK)
                   ON D.CHNL_CD = M.CHNL_CD
                  AND D.SL_RLSE_NO = M.SL_RLSE_NO
                WHERE M.CHNL_CD = @CHNL_CD
                  AND M.SL_RLSE_NO = @ORD_NO
                  AND D.SL_RLSE_SEQ = @ORD_SEQ
           )
            SET @RTN_MSG = N'연결된 수주 마스터 또는 디테일 데이터가 없습니다.';

        /* PROD_ORD_SEQ=1은 생성 시 만들어지는 기준행이며, 2 이상은 실제 실적행이다. */
        IF @RTN_MSG IS NULL
           AND EXISTS
           (
               SELECT 1
                 FROM dbo.TB_FPRF_N2ND_STEP_ROUT AS S WITH (XLOCK, HOLDLOCK)
                WHERE S.CHNL_CD = @CHNL_CD
                  AND S.PROD_ORD_NO = @LOT_DIV_NO
                  AND
                  (
                      ISNULL(S.PROD_ORD_SEQ, 0) > 1
                      OR
                      (
                          S.PROD_ORD_SEQ = 1
                          AND
                          (
                              S.ITM_QTY IS NOT NULL
                              OR NULLIF(LTRIM(RTRIM(S.MAKE_USR_ID)), '') IS NOT NULL
                              OR S.MAKE_ST_DT IS NOT NULL
                              OR S.MAKE_END_DT IS NOT NULL
                              OR NULLIF(LTRIM(RTRIM(S.EQ_NO)), '') IS NOT NULL
                              OR NULLIF(LTRIM(RTRIM(S.MOLD_NO)), '') IS NOT NULL
                              OR NULLIF(LTRIM(RTRIM(S.INSRL_NO)), '') IS NOT NULL
                              OR S.INSRL_SEQ IS NOT NULL
                              OR NULLIF(LTRIM(RTRIM(S.OK_FLG)), '') IS NOT NULL
                              OR NULLIF(LTRIM(RTRIM(S.N2ND_ROUT_RMK)), '') IS NOT NULL
                              OR NULLIF(LTRIM(RTRIM(S.LOC_CD)), '') IS NOT NULL
                              OR ISNULL(S.CLZ_FLG, 'Y') <> 'Y'
                          )
                      )
                  )
           )
            SET @RTN_MSG = N'작업 실적 또는 진행 정보가 있어 수정할 수 없습니다.';

        /* 기존 생산실적 테이블에 연결된 데이터도 수정 차단 */
        IF @RTN_MSG IS NULL
           AND EXISTS
           (
               SELECT 1
                 FROM dbo.TB_PROD_JB_ORD AS J WITH (XLOCK, HOLDLOCK)
                WHERE J.CHNL_CD = @CHNL_CD
                  AND J.LOT_DIV_NO = @LOT_DIV_NO
                  AND J.LOT_DIV_SEQ = @LOT_DIV_SEQ
           )
            SET @RTN_MSG = N'등록된 생산실적이 있어 수정할 수 없습니다.';

        /* 기준 JOIN 행에 투입/잔량 정보가 기록된 경우 진행 건으로 판단 */
        IF @RTN_MSG IS NULL
           AND EXISTS
           (
               SELECT 1
                 FROM dbo.TB_FPRF_N2ND_STEP_ROUT AS S WITH (XLOCK, HOLDLOCK)
                 JOIN dbo.TB_FPRF_N2ND_JOIN_ROUT AS J WITH (XLOCK, HOLDLOCK)
                   ON J.CHNL_CD = S.CHNL_CD
                  AND J.PROC_LOT_NO = S.PROC_LOT_NO
                WHERE S.CHNL_CD = @CHNL_CD
                  AND S.PROD_ORD_NO = @LOT_DIV_NO
                  AND
                  (
                      J.ITM_USE_QTY IS NOT NULL
                      OR NULLIF(LTRIM(RTRIM(J.UOM_CD)), '') IS NOT NULL
                      OR J.INP_MNTS IS NOT NULL
                      OR J.ITM_RMN_QTY IS NOT NULL
                      OR J.UPD_DT > DATEADD(SECOND, 1, J.CRE_DT)
                  )
           )
            SET @RTN_MSG = N'공정 투입 또는 진행 정보가 있어 수정할 수 없습니다.';

        /* 검사/포장/작업투입 등 후속 상태가 생성된 작업지시 차단 */
        IF @RTN_MSG IS NULL
           AND EXISTS
           (
               SELECT 1
                 FROM dbo.TB_PROD_LOT_DIV AS L WITH (UPDLOCK, HOLDLOCK)
                WHERE L.CHNL_CD = @CHNL_CD
                  AND L.LOT_DIV_NO = @LOT_DIV_NO
                  AND L.LOT_DIV_SEQ = @LOT_DIV_SEQ
                  AND
                  (
                      L.INP_WRK_DT IS NOT NULL
                      OR NULLIF(LTRIM(RTRIM(L.INP_WRK_HR)), '') IS NOT NULL
                      OR ISNULL(NULLIF(LTRIM(RTRIM(L.WRK_DIR_PPR_FLG)), ''), 'N') <> 'N'
                      OR NULLIF(LTRIM(RTRIM(L.PCK_FLG)), '') IS NOT NULL
                      OR NULLIF(LTRIM(RTRIM(L.INSP_FLG)), '') IS NOT NULL
                      OR L.INSP_DT IS NOT NULL
                      OR NULLIF(LTRIM(RTRIM(L.INSP_DESC)), '') IS NOT NULL
                      OR NULLIF(LTRIM(RTRIM(L.PRSS_INSP_FLG)), '') IS NOT NULL
                      OR NULLIF(LTRIM(RTRIM(L.LOT_NO)), '') IS NOT NULL
                      OR L.MTRL_MAKE_DT IS NOT NULL
                      OR L.GD_QTY IS NOT NULL
                      OR L.BAD_QTY IS NOT NULL
                      OR NULLIF(LTRIM(RTRIM(L.BAD_CD)), '') IS NOT NULL
                  )
           )
            SET @RTN_MSG = N'검사 또는 후속 작업 상태가 있어 수정할 수 없습니다.';

        /* 정입고/가입고 상세 연결 확인 */
        IF @RTN_MSG IS NULL
           AND EXISTS
           (
               SELECT 1
                 FROM dbo.TB_INAUD_DTL AS D WITH (XLOCK, HOLDLOCK)
                WHERE D.CHNL_CD = @CHNL_CD
                  AND
                  (
                      (D.ORD_NO = @LOT_DIV_NO AND D.ORD_SEQ = @LOT_DIV_SEQ)
                      OR D.LOT_DIV_NO = @LOT_DIV_NO
                  )
           )
            SET @RTN_MSG = N'입고 데이터가 연결되어 있어 수정할 수 없습니다.';

        IF @RTN_MSG IS NOT NULL
        BEGIN
            ROLLBACK TRANSACTION;
            SELECT
                  '0' AS RTN_CD
                , @RTN_MSG AS RTN_MSG
                , @LOT_DIV_NO AS LOT_DIV_NO
                , @LOT_DIV_SEQ AS LOT_DIV_SEQ;
            RETURN;
        END;

        UPDATE dbo.TB_PROD_LOT_DIV
           SET LOT_DIV_QTY = @LOT_DIV_QTY
             , LOT_DIV_RMK = @MM_RMK
             , PROD_PLN_DT = @PROD_PLN_DT
             , MAKE_END_DT = @MAKE_END_DT
             , DY_NGT_FLG = ISNULL(@DY_NGT_FLG, DY_NGT_FLG)
             , WRK_MAN_CD = @WRK_MAN_CD
             , UPD_USR_ID = @UPD_USR_ID
             , UPD_DT = GETDATE()
         WHERE CHNL_CD = @CHNL_CD
           AND LOT_DIV_NO = @LOT_DIV_NO
           AND LOT_DIV_SEQ = @LOT_DIV_SEQ
           AND ORD_NO IS NOT NULL
           AND ORD_SEQ IS NOT NULL;

        COMMIT TRANSACTION;

        SELECT
              '1' AS RTN_CD
            , N'수정 처리되었습니다.' AS RTN_MSG
            , @LOT_DIV_NO AS LOT_DIV_NO
            , @LOT_DIV_SEQ AS LOT_DIV_SEQ;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0
            ROLLBACK TRANSACTION;

        SELECT
              '0' AS RTN_CD
            , ERROR_MESSAGE() AS RTN_MSG
            , @LOT_DIV_NO AS LOT_DIV_NO
            , @LOT_DIV_SEQ AS LOT_DIV_SEQ;
    END CATCH;
END;
GO
