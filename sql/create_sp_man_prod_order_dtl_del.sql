USE [KSTD];
GO

CREATE OR ALTER PROCEDURE dbo.SP_MAN_PROD_ORDER_DTL_DEL
      @CHNL_CD      VARCHAR(50)
    , @LOT_DIV_NO   VARCHAR(50)
    , @LOT_DIV_SEQ  INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @TARGET_FOUND BIT = 0;
    DECLARE @ORD_NO VARCHAR(50);
    DECLARE @ORD_SEQ INT;
    DECLARE @SAME_LOT_COUNT INT;
    DECLARE @RTN_MSG NVARCHAR(500);

    BEGIN TRY
        BEGIN TRANSACTION;

        SELECT
              @TARGET_FOUND = 1
            , @ORD_NO = L.ORD_NO
            , @ORD_SEQ = L.ORD_SEQ
          FROM dbo.TB_PROD_LOT_DIV AS L WITH (XLOCK, HOLDLOCK)
         WHERE L.CHNL_CD = @CHNL_CD
           AND L.LOT_DIV_NO = @LOT_DIV_NO
           AND L.LOT_DIV_SEQ = @LOT_DIV_SEQ;

        IF @TARGET_FOUND = 0
            SET @RTN_MSG = N'삭제 대상 작업지시가 없습니다.';
        ELSE IF @ORD_NO IS NULL OR @ORD_SEQ IS NULL
            SET @RTN_MSG = N'주문생산 작업지시만 삭제할 수 있습니다.';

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

        /*
            현행 삭제 트리거는 LOT_DIV_SEQ 없이 LOT_DIV_NO의 STEP/JOIN 전체를 삭제한다.
            같은 LOT 번호를 공유하는 형제 작업지시가 있으면 개별 삭제하지 않는다.
        */
        IF @RTN_MSG IS NULL
        BEGIN
            SELECT @SAME_LOT_COUNT = COUNT(*)
              FROM dbo.TB_PROD_LOT_DIV AS L WITH (UPDLOCK, HOLDLOCK)
             WHERE L.CHNL_CD = @CHNL_CD
               AND L.LOT_DIV_NO = @LOT_DIV_NO;

            IF @SAME_LOT_COUNT > 1
                SET @RTN_MSG = N'동일 LOT 번호를 공유하는 작업지시가 있어 개별 삭제할 수 없습니다.';
        END;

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
            SET @RTN_MSG = N'작업 실적 또는 진행 정보가 있어 삭제할 수 없습니다.';

        IF @RTN_MSG IS NULL
           AND EXISTS
           (
               SELECT 1
                 FROM dbo.TB_PROD_JB_ORD AS J WITH (XLOCK, HOLDLOCK)
                WHERE J.CHNL_CD = @CHNL_CD
                  AND J.LOT_DIV_NO = @LOT_DIV_NO
                  AND J.LOT_DIV_SEQ = @LOT_DIV_SEQ
           )
            SET @RTN_MSG = N'등록된 생산실적이 있어 삭제할 수 없습니다.';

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
            SET @RTN_MSG = N'공정 투입 또는 진행 정보가 있어 삭제할 수 없습니다.';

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
            SET @RTN_MSG = N'검사 또는 후속 작업 상태가 있어 삭제할 수 없습니다.';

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
            SET @RTN_MSG = N'입고 데이터가 연결되어 있어 삭제할 수 없습니다.';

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

        /* 활성 IUD_TB_PROD_LOT_DIV 트리거가 미진행 기준 STEP/JOIN을 함께 정리한다. */
        DELETE FROM dbo.TB_PROD_LOT_DIV
         WHERE CHNL_CD = @CHNL_CD
           AND LOT_DIV_NO = @LOT_DIV_NO
           AND LOT_DIV_SEQ = @LOT_DIV_SEQ
           AND ORD_NO IS NOT NULL
           AND ORD_SEQ IS NOT NULL;

        IF @@ROWCOUNT <> 1
            THROW 51001, N'삭제 대상 작업지시가 변경되었거나 존재하지 않습니다.', 1;

        COMMIT TRANSACTION;

        SELECT
              '1' AS RTN_CD
            , N'삭제 처리되었습니다.' AS RTN_MSG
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
