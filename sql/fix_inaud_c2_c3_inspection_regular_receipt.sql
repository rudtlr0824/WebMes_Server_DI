USE KSTD;
GO

/*
    INS_TB_INAUD_TMP 내부의 TB_INAUD_TMP UPDATE는 활성 UPDATE 트리거가
    없다는 현재 운영 전제를 사용한다. 예기치 않은 연쇄 실행을 막기 위해
    배포 시 활성 UPDATE 트리거가 있으면 객체 변경 전에 중단한다.
*/
IF EXISTS
(
    SELECT 1
      FROM sys.triggers T
      JOIN sys.trigger_events E
        ON E.object_id = T.object_id
     WHERE T.parent_id = OBJECT_ID('dbo.TB_INAUD_TMP')
       AND E.type_desc = 'UPDATE'
       AND T.is_disabled = 0
)
    THROW 51901, 'Active UPDATE trigger exists on dbo.TB_INAUD_TMP.', 1;
GO

/*
    WEB MES C2/C3 수입검사·정입고 수정

    적용 전제
    - CHNL_CD별 품목의 TB_CD_ITM.ACT_INSP_FLG가 'Y'이면 수입검사 대상이다.
    - 검사 대상은 TB_INAUD_TMP.INSP_FLG='Y' 판정 후 정입고 화면에서 수동 처리한다.
    - 검사 비대상(ACT_INSP_FLG<>'Y')은 가입고 INSERT 시 INSP_FLG='M'으로 기록하고
      기존 정책대로 정입고를 자동 생성한다.
    - 품목 등록/수정 프로시저가 ACT_INSP_FLG NULL을 'N'으로 저장하므로,
      레거시 NULL/빈 문자열도 'N'(검사 비대상)과 동일하게 처리한다.
    - 비활성 UPD_TB_INAUD_TMP 트리거는 활성화하거나 변경하지 않는다.

    이 스크립트는 기존 운영 데이터의 복구/삭제를 수행하지 않는다.
*/

CREATE OR ALTER TRIGGER dbo.INS_TB_INAUD_TMP
ON dbo.TB_INAUD_TMP
FOR INSERT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    /* 가입고 등록 시 발주 입고수량은 건별 합계만 한 번 증가시킨다. */
    UPDATE P
       SET P.PUR_IN_QTY = ISNULL(P.PUR_IN_QTY, 0) + I.ITM_QTY
      FROM dbo.TB_PUR_ORD_DTL P
      JOIN
      (
          SELECT CHNL_CD
               , PUR_ORD_NO
               , PUR_ORD_SEQ
               , SUM(ITM_QTY) AS ITM_QTY
            FROM inserted
           GROUP BY CHNL_CD, PUR_ORD_NO, PUR_ORD_SEQ
      ) I
        ON P.CHNL_CD     = I.CHNL_CD
       AND P.PUR_ORD_NO  = I.PUR_ORD_NO
       AND P.PUR_ORD_SEQ = I.PUR_ORD_SEQ;

    /* 검사 비대상 품목의 판정값을 명시적으로 'M'(무검사)으로 기록한다. */
    UPDATE T
       SET T.INSP_FLG = 'M'
      FROM dbo.TB_INAUD_TMP T
      JOIN inserted I
        ON T.CHNL_CD       = I.CHNL_CD
       AND T.INAUD_TMP_NO  = I.INAUD_TMP_NO
       AND T.INAUD_TMP_SEQ = I.INAUD_TMP_SEQ
      JOIN dbo.TB_CD_ITM C
        ON C.CHNL_CD = I.CHNL_CD
       AND C.ITM_CD  = I.ITM_CD
     WHERE ISNULL(NULLIF(LTRIM(RTRIM(C.ACT_INSP_FLG)), ''), 'N') <> 'Y';

    /*
        자동 정입고는 ACT_INSP_FLG가 명시적인 'Y'가 아닌 품목만 처리한다.
        레거시 NULL/빈 문자열은 품목 등록/수정 기본 정책인 'N'으로 간주한다.
        INSERTED.INSP_FLG가 NULL이어도 검사 대상 품목은 이 커서에 포함되지 않는다.
        커서를 사용해 다건 INSERT에서도 정입고번호를 건별로 안전하게 채번한다.
    */
    DECLARE
          @CHNL_CD       VARCHAR(50)
        , @INAUD_TMP_NO  VARCHAR(20)
        , @INAUD_TMP_SEQ NUMERIC(5,0)
        , @INAUD_DT      DATETIME
        , @AREA_CD       VARCHAR(20)
        , @PUR_ORD_NO    VARCHAR(50)
        , @PUR_ORD_SEQ   NUMERIC(5,0)
        , @CO_CD         VARCHAR(20)
        , @LOC_CD        VARCHAR(20)
        , @ITM_CD        VARCHAR(50)
        , @ITM_QTY       NUMERIC(25,6)
        , @ITM_PRC       NUMERIC(18,2)
        , @ITM_AMT       NUMERIC(18,2)
        , @LOT_NO        VARCHAR(50)
        , @CRE_USR_ID    VARCHAR(20)
        , @CRE_DT        DATETIME
        , @UPD_USR_ID    VARCHAR(20)
        , @UPD_DT        DATETIME
        , @SEQ           INT
        , @DT            VARCHAR(8)
        , @INSRL_NO      VARCHAR(15);

    DECLARE AUTO_RGU_CURSOR CURSOR LOCAL FAST_FORWARD FOR
        SELECT I.CHNL_CD
             , I.INAUD_TMP_NO
             , I.INAUD_TMP_SEQ
             , I.INAUD_DT
             , I.AREA_CD
             , I.PUR_ORD_NO
             , I.PUR_ORD_SEQ
             , I.CO_CD
             , I.LOC_CD
             , I.ITM_CD
             , I.ITM_QTY
             , I.ITM_PRC
             , I.ITM_AMT
             , I.LOT_NO
             , I.CRE_USR_ID
             , I.CRE_DT
             , I.UPD_USR_ID
             , I.UPD_DT
          FROM inserted I
          JOIN dbo.TB_CD_ITM C
            ON C.CHNL_CD = I.CHNL_CD
           AND C.ITM_CD  = I.ITM_CD
         WHERE ISNULL(NULLIF(LTRIM(RTRIM(C.ACT_INSP_FLG)), ''), 'N') <> 'Y'
           AND NOT EXISTS
           (
               SELECT 1
                 FROM dbo.TB_INAUD_DTL D
                WHERE D.CHNL_CD     = I.CHNL_CD
                  AND D.INAUD_CD    = 'RGU'
                  AND D.PRV_ORD_NO  = I.INAUD_TMP_NO
                  AND D.PRV_ORD_SEQ = I.INAUD_TMP_SEQ
           );

    OPEN AUTO_RGU_CURSOR;

    FETCH NEXT FROM AUTO_RGU_CURSOR INTO
          @CHNL_CD, @INAUD_TMP_NO, @INAUD_TMP_SEQ, @INAUD_DT, @AREA_CD
        , @PUR_ORD_NO, @PUR_ORD_SEQ, @CO_CD, @LOC_CD, @ITM_CD
        , @ITM_QTY, @ITM_PRC, @ITM_AMT, @LOT_NO
        , @CRE_USR_ID, @CRE_DT, @UPD_USR_ID, @UPD_DT;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        SET @DT = CONVERT(VARCHAR(8), @INAUD_DT, 112);

        EXEC @SEQ = dbo.SP_SYS_SEQ
              @chnlCd = @CHNL_CD
            , @gu     = '1'
            , @dt     = @DT;

        SET @INSRL_NO =
              'I'
            + SUBSTRING(@DT, 3, 6)
            + '-'
            + FORMAT(@SEQ, '0000');

        INSERT INTO dbo.TB_INAUD_MAST
        (
              CHNL_CD, INSRL_NO, INAUD_DT, ORD_TP_CD, RQST_EMPE_ID
            , IO_CD, CO_CD, CRE_USR_ID, CRE_DT, UPD_USR_ID, UPD_DT, AREA_CD
        )
        VALUES
        (
              @CHNL_CD, @INSRL_NO, @INAUD_DT, 'RGU', @CRE_USR_ID
            , 'I', @CO_CD, @CRE_USR_ID, @CRE_DT, @UPD_USR_ID, @UPD_DT, @AREA_CD
        );

        INSERT INTO dbo.TB_INAUD_DTL
        (
              CHNL_CD, INSRL_NO, INSRL_SEQ, INAUD_CD, ITM_CD, INAUD_QTY
            , ORD_NO, ORD_SEQ, CRE_USR_ID, CRE_DT, UPD_USR_ID, UPD_DT
            , LOC_CD, CO_NO, INAUD_PRC, INAUD_AMT, LOT_NO
            , PRV_ORD_NO, PRV_ORD_SEQ
        )
        VALUES
        (
              @CHNL_CD, @INSRL_NO, 1, 'RGU', @ITM_CD, @ITM_QTY
            , @PUR_ORD_NO, @PUR_ORD_SEQ, @CRE_USR_ID, @CRE_DT, @UPD_USR_ID, @UPD_DT
            , @LOC_CD, @CO_CD, @ITM_PRC, @ITM_AMT, @LOT_NO
            , @INAUD_TMP_NO, @INAUD_TMP_SEQ
        );

        INSERT INTO dbo.TB_INAUD_TMP_ITF
        (
              CHNL_CD, INAUD_TMP_NO, INAUD_TMP_SEQ, INSRL_NO
        )
        VALUES
        (
              @CHNL_CD, @INAUD_TMP_NO, @INAUD_TMP_SEQ, @INSRL_NO
        );

        FETCH NEXT FROM AUTO_RGU_CURSOR INTO
              @CHNL_CD, @INAUD_TMP_NO, @INAUD_TMP_SEQ, @INAUD_DT, @AREA_CD
            , @PUR_ORD_NO, @PUR_ORD_SEQ, @CO_CD, @LOC_CD, @ITM_CD
            , @ITM_QTY, @ITM_PRC, @ITM_AMT, @LOT_NO
            , @CRE_USR_ID, @CRE_DT, @UPD_USR_ID, @UPD_DT;
    END;

    CLOSE AUTO_RGU_CURSOR;
    DEALLOCATE AUTO_RGU_CURSOR;
END;
GO

CREATE OR ALTER PROCEDURE dbo.SP_INAUD_RGU_MST_LIST
      @CHNL_CD VARCHAR(50)
    , @FM_DT   VARCHAR(10)
    , @TO_DT   VARCHAR(10)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @FM_DATE DATE = TRY_CONVERT(DATE, @FM_DT, 23);
    DECLARE @TO_DATE DATE = TRY_CONVERT(DATE, @TO_DT, 23);

    IF @FM_DATE IS NULL
        THROW 51501, 'FM_DT must be YYYY-MM-DD.', 1;

    IF @TO_DATE IS NULL
        THROW 51502, 'TO_DT must be YYYY-MM-DD.', 1;

    IF @FM_DATE > @TO_DATE
        THROW 51503, 'FM_DT cannot be greater than TO_DT.', 1;

    SELECT DISTINCT
           Y.CO_NO
         , Y.CO_NM
      FROM dbo.TB_INAUD_TMP X
      JOIN dbo.TB_CD_CO Y
        ON X.CO_CD   = Y.CO_NO
       AND X.CHNL_CD = Y.CHNL_CD
     WHERE X.CHNL_CD = @CHNL_CD
       AND X.INAUD_DT >= @FM_DATE
       AND X.INAUD_DT < DATEADD(DAY, 1, @TO_DATE)
       AND X.INSP_FLG = 'Y'
       AND X.ITM_QTY >
           (
               SELECT ISNULL(SUM(Z.INAUD_QTY), 0)
                 FROM dbo.TB_INAUD_DTL Z
                WHERE Z.CHNL_CD     = X.CHNL_CD
                  AND Z.INAUD_CD    = 'RGU'
                  AND Z.PRV_ORD_NO  = X.INAUD_TMP_NO
                  AND Z.PRV_ORD_SEQ = X.INAUD_TMP_SEQ
           );
END;
GO

CREATE OR ALTER PROCEDURE dbo.SP_INAUD_RGU_DTL_LIST
      @CHNL_CD VARCHAR(50)
    , @FM_DT   VARCHAR(10)
    , @TO_DT   VARCHAR(10)
    , @CO_CD   VARCHAR(20) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @FM_DATE DATE = TRY_CONVERT(DATE, @FM_DT, 23);
    DECLARE @TO_DATE DATE = TRY_CONVERT(DATE, @TO_DT, 23);

    IF @FM_DATE IS NULL
        THROW 51601, 'FM_DT must be YYYY-MM-DD.', 1;

    IF @TO_DATE IS NULL
        THROW 51602, 'TO_DT must be YYYY-MM-DD.', 1;

    IF @FM_DATE > @TO_DATE
        THROW 51603, 'FM_DT cannot be greater than TO_DT.', 1;

    SELECT ROW_NUMBER() OVER (ORDER BY (SELECT 1)) AS RN
         , CONVERT(VARCHAR(10), X1.PUR_DT, 23) AS PUR_DT
         , X1.PUR_ORD_NO + ' / ' + CONVERT(VARCHAR, X1.PUR_ORD_SEQ) AS PUR_ORD_NM
         , X.ITM_CD
         , X2.ITM_NM
         , X2.ITM_SZ_NM
         , X.ITM_QTY
         , X.ITM_QTY - X3.RGU_QTY AS PUR_RMN_QTY
         , X.ITM_QTY - X3.RGU_QTY AS PUR_IN_QTY
         , dbo.CD_SYS_CLSS_FNC(X.CHNL_CD, 'L-003', X2.UOM_CD) AS UOM_NM
         , X1.CO_UT_PRC
         /* 기존 화면 산식(기정입고수량 × 단가)을 유지한다. */
         , X1.CO_UT_PRC * X3.RGU_QTY AS PUR_AMT
         , X.INAUD_TMP_NO + ' / ' + CONVERT(VARCHAR, X.INAUD_TMP_SEQ) AS INAUD_TMP_NM
         , X.ITM_RMK
         , dbo.PUR_N1ST_GRP_NM_FNC(
               X2.CHNL_CD, X2.ITM_GRP_CLSS_CD, X2.N1ST_ITM_GRP_CD
           ) AS N1ST_ITM_GRP_NM
         , (
               SELECT CAR_TP_NM
                 FROM dbo.TB_CD_CAR_TP T5
                WHERE T5.CHNL_CD   = X2.CHNL_CD
                  AND T5.CAR_TP_CD = X2.MTRL_NM_CD
           ) AS MTRL_NM_NM
         , X.INAUD_TMP_NO
         , X.INAUD_TMP_SEQ
         , X1.PUR_ORD_NO
         , X1.PUR_ORD_SEQ
      FROM dbo.TB_INAUD_TMP X
     OUTER APPLY
     (
         SELECT T1.PUR_DT
              , T2.CO_UT_PRC
              , T2.PUR_QTY
              , T2.PUR_ORD_NO
              , T2.PUR_ORD_SEQ
           FROM dbo.TB_PUR_ORD T1
           JOIN dbo.TB_PUR_ORD_DTL T2
             ON T1.CHNL_CD    = T2.CHNL_CD
            AND T1.PUR_ORD_NO = T2.PUR_ORD_NO
          WHERE T1.CHNL_CD        = X.CHNL_CD
            AND T1.PUR_ORD_NO     = X.PUR_ORD_NO
            AND T2.PUR_ORD_SEQ    = X.PUR_ORD_SEQ
     ) X1
     OUTER APPLY
     (
         SELECT T3.ITM_NM
              , T3.ITM_SZ_NM
              , T3.N1ST_ITM_GRP_CD
              , T3.MTRL_NM_CD
              , T3.CHNL_CD
              , T3.ITM_GRP_CLSS_CD
              , T3.UOM_CD
           FROM dbo.TB_CD_ITM T3
          WHERE T3.CHNL_CD = X.CHNL_CD
            AND T3.ITM_CD  = X.ITM_CD
     ) X2
     OUTER APPLY
     (
         SELECT ISNULL(SUM(Y.INAUD_QTY), 0) AS RGU_QTY
           FROM dbo.TB_INAUD_DTL Y
          WHERE Y.CHNL_CD     = X.CHNL_CD
            AND Y.INAUD_CD    = 'RGU'
            AND Y.PRV_ORD_NO  = X.INAUD_TMP_NO
            AND Y.PRV_ORD_SEQ = X.INAUD_TMP_SEQ
     ) X3
     WHERE X.CHNL_CD = @CHNL_CD
       AND X.INSP_FLG = 'Y'
       /* MST_LIST와 동일하게 가입고일을 조회기간 기준으로 사용한다. */
       AND X.INAUD_DT >= @FM_DATE
       AND X.INAUD_DT < DATEADD(DAY, 1, @TO_DATE)
       AND (@CO_CD IS NULL OR @CO_CD = '' OR X.CO_CD = @CO_CD)
       AND X.ITM_QTY > X3.RGU_QTY;
END;
GO

CREATE OR ALTER PROCEDURE dbo.SP_INAUD_RGU_INS
      @CHNL_CD      VARCHAR(50)
    , @INAUD_DT     DATETIME
    , @INAUD_RMK    VARCHAR(500) = NULL
    , @CO_NO        VARCHAR(50)
    , @ORD_TP_CD    VARCHAR(3) = NULL
    , @LOC_CD       VARCHAR(20)
    , @ITM_CD       VARCHAR(50)
    , @INAUD_QTY    NUMERIC(18,5)
    , @ORD_NO       VARCHAR(50)
    , @ORD_SEQ      NUMERIC(5,0)
    , @INAUD_PRC    NUMERIC(18,2) = NULL
    , @INAUD_AMT    NUMERIC(18,2) = NULL
    , @PRV_ORD_NO   VARCHAR(50)
    , @PRV_ORD_SEQ  INT
    , @CRE_USR_ID   VARCHAR(20)
    , @UPD_USR_ID   VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @RTN          INT;
    DECLARE @SEQ_DT       VARCHAR(8);
    DECLARE @INSRL_NO     VARCHAR(15);
    DECLARE @INSRL_SEQ    NUMERIC(5,0);
    DECLARE @TMP_QTY      NUMERIC(25,6);
    DECLARE @RGU_QTY      NUMERIC(25,6);
    DECLARE @TMP_INSP_FLG VARCHAR(1);
    DECLARE @TMP_ITM_CD   VARCHAR(50);
    DECLARE @TMP_ORD_NO   VARCHAR(50);
    DECLARE @TMP_ORD_SEQ  NUMERIC(5,0);

    BEGIN TRY
        BEGIN TRANSACTION;

        SELECT @TMP_QTY      = T.ITM_QTY
             , @TMP_INSP_FLG = T.INSP_FLG
             , @TMP_ITM_CD   = T.ITM_CD
             , @TMP_ORD_NO   = T.PUR_ORD_NO
             , @TMP_ORD_SEQ  = T.PUR_ORD_SEQ
          FROM dbo.TB_INAUD_TMP T WITH (UPDLOCK, HOLDLOCK)
         WHERE T.CHNL_CD       = @CHNL_CD
           AND T.INAUD_TMP_NO  = @PRV_ORD_NO
           AND T.INAUD_TMP_SEQ = @PRV_ORD_SEQ;

        IF @TMP_QTY IS NULL
            THROW 51802, 'Temporary receipt was not found.', 1;

        IF ISNULL(@TMP_INSP_FLG, '') <> 'Y'
            THROW 51803, 'Only passed inspection items can be received manually.', 1;

        IF @TMP_ITM_CD <> @ITM_CD
           OR @TMP_ORD_NO <> @ORD_NO
           OR @TMP_ORD_SEQ <> @ORD_SEQ
            THROW 51804, 'Temporary receipt and request information do not match.', 1;

        SELECT @RGU_QTY = ISNULL(SUM(D.INAUD_QTY), 0)
          FROM dbo.TB_INAUD_DTL D WITH (UPDLOCK, HOLDLOCK)
         WHERE D.CHNL_CD     = @CHNL_CD
           AND D.INAUD_CD    = 'RGU'
           AND D.PRV_ORD_NO  = @PRV_ORD_NO
           AND D.PRV_ORD_SEQ = @PRV_ORD_SEQ;

        IF @INAUD_QTY IS NULL OR @INAUD_QTY <= 0
            THROW 51805, 'INAUD_QTY must be greater than zero.', 1;

        IF @RGU_QTY + @INAUD_QTY > @TMP_QTY
            THROW 51806, 'Regular receipt quantity exceeds the remaining quantity.', 1;

        SET @SEQ_DT = CONVERT(VARCHAR(8), @INAUD_DT, 112);

        EXEC @RTN = dbo.SP_SYS_SEQ
              @chnlCd = @CHNL_CD
            , @gu     = '1'
            , @dt     = @SEQ_DT;

        IF @RTN IS NULL
            THROW 51801, 'Failed to create INSRL_NO sequence.', 1;

        SET @INSRL_NO =
              'I'
            + SUBSTRING(@SEQ_DT, 3, 6)
            + '-'
            + FORMAT(@RTN, '0000');

        INSERT INTO dbo.TB_INAUD_MAST
        (
              CHNL_CD, INSRL_NO, INAUD_DT, IO_CD, INAUD_RMK
            , CRE_USR_ID, CRE_DT, UPD_USR_ID, UPD_DT
            , AREA_CD, CO_CD, ORD_TP_CD
        )
        VALUES
        (
              @CHNL_CD, @INSRL_NO, @INAUD_DT, 'I', @INAUD_RMK
            , @CRE_USR_ID, GETDATE(), @UPD_USR_ID, GETDATE()
            , '001', @CO_NO, @ORD_TP_CD
        );

        SELECT @INSRL_SEQ = ISNULL(MAX(INSRL_SEQ), 0) + 1
          FROM dbo.TB_INAUD_DTL WITH (UPDLOCK, HOLDLOCK)
         WHERE CHNL_CD  = @CHNL_CD
           AND INSRL_NO = @INSRL_NO;

        INSERT INTO dbo.TB_INAUD_DTL
        (
              CHNL_CD, INSRL_NO, INSRL_SEQ, LOC_CD, CO_NO, INAUD_CD
            , ITM_CD, INAUD_QTY, ORD_NO, ORD_SEQ, INAUD_PRC, INAUD_AMT
            , INAUD_RMK, CRE_USR_ID, CRE_DT, UPD_USR_ID, UPD_DT
            , PRV_ORD_NO, PRV_ORD_SEQ
        )
        VALUES
        (
              @CHNL_CD, @INSRL_NO, @INSRL_SEQ, @LOC_CD, @CO_NO, 'RGU'
            , @ITM_CD, @INAUD_QTY, @ORD_NO, @ORD_SEQ, @INAUD_PRC, @INAUD_AMT
            , @INAUD_RMK, @CRE_USR_ID, GETDATE(), @UPD_USR_ID, GETDATE()
            , @PRV_ORD_NO, @PRV_ORD_SEQ
        );

        IF NOT EXISTS
        (
            SELECT 1
              FROM dbo.TB_INAUD_TMP_ITF
             WHERE CHNL_CD       = @CHNL_CD
               AND INAUD_TMP_NO  = @PRV_ORD_NO
               AND INAUD_TMP_SEQ = @PRV_ORD_SEQ
               AND INSRL_NO      = @INSRL_NO
        )
        BEGIN
            INSERT INTO dbo.TB_INAUD_TMP_ITF
            (
                  CHNL_CD, INAUD_TMP_NO, INAUD_TMP_SEQ, INSRL_NO
            )
            VALUES
            (
                  @CHNL_CD, @PRV_ORD_NO, @PRV_ORD_SEQ, @INSRL_NO
            );
        END;

        COMMIT TRANSACTION;

        SELECT 'OK'        AS RTN_CD
             , N'등록 완료' AS RTN_MSG
             , @CHNL_CD     AS CHNL_CD
             , @INSRL_NO    AS INSRL_NO
             , @INSRL_SEQ   AS INSRL_SEQ;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        THROW;
    END CATCH;
END;
GO

CREATE OR ALTER PROCEDURE dbo.SP_INAUD_RGU_HIST
      @CHNL_CD VARCHAR(50)
    , @FM_DT   VARCHAR(10)
    , @TO_DT   VARCHAR(10)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @FM_DATE DATE = TRY_CONVERT(DATE, @FM_DT, 23);
    DECLARE @TO_DATE DATE = TRY_CONVERT(DATE, @TO_DT, 23);

    IF @FM_DATE IS NULL
        THROW 51701, 'FM_DT must be YYYY-MM-DD.', 1;

    IF @TO_DATE IS NULL
        THROW 51702, 'TO_DT must be YYYY-MM-DD.', 1;

    IF @FM_DATE > @TO_DATE
        THROW 51703, 'FM_DT cannot be greater than TO_DT.', 1;

    SELECT ROW_NUMBER() OVER (
               PARTITION BY T1.CHNL_CD
               ORDER BY T1.ITM_CD, T1.CRE_DT
           ) AS RN
         , CONVERT(VARCHAR, T1.CRE_DT, 23) AS CRE_DT
         , T1.INSRL_NO + ' / ' + CONVERT(VARCHAR, T1.INSRL_SEQ) AS INSRL_NM
         , dbo.CD_COMPANY_NM_FNC(T1.CHNL_CD, T1.CO_NO) AS CO_NM
         , T1.ITM_CD
         , X2.ITM_NM
         , X2.ITM_SZ_NM
         , X1.PUR_QTY
         , X3.ITM_QTY
         , T1.INAUD_QTY
         , X3.ITM_QTY - T1.INAUD_QTY AS PUR_RMN_QTY
         , dbo.CD_SYS_CLSS_FNC(T1.CHNL_CD, 'L-003', X2.UOM_CD) AS UOM_NM
         , T1.INAUD_PRC
         , T1.INAUD_AMT
         , T1.ORD_NO + ' / ' + CONVERT(VARCHAR, T1.ORD_SEQ) AS PUR_ORD_NM
         , T1.INAUD_RMK
         , X2.ITM_GRP_CLSS_CD
         , X2.N1ST_ITM_GRP_CD
         , dbo.PUR_N1ST_GRP_NM_FNC(
               T1.CHNL_CD, X2.ITM_GRP_CLSS_CD, X2.N1ST_ITM_GRP_CD
           ) AS N1ST_ITM_GRP_NM
         , (
               SELECT CAR_TP_NM
                 FROM dbo.TB_CD_CAR_TP T5
                WHERE T5.CHNL_CD   = X2.CHNL_CD
                  AND T5.CAR_TP_CD = X2.MTRL_NM_CD
           ) AS MTRL_NM_NM
         , T1.ORD_NO
         , T1.ORD_SEQ
         , T1.INSRL_NO
         , T1.INSRL_SEQ
         , T1.CO_NO
      FROM dbo.TB_INAUD_DTL T1
     OUTER APPLY
     (
         SELECT X.PUR_QTY
              , X.PUR_ORD_NO
              , X.PUR_ORD_SEQ
           FROM dbo.TB_PUR_ORD_DTL X
          WHERE X.CHNL_CD     = T1.CHNL_CD
            AND X.PUR_ORD_NO  = T1.ORD_NO
            AND X.PUR_ORD_SEQ = T1.ORD_SEQ
     ) X1
     OUTER APPLY
     (
         SELECT X.ITM_NM
              , X.ITM_SZ_NM
              , X.ITM_GRP_CLSS_CD
              , X.N1ST_ITM_GRP_CD
              , X.MTRL_NM_CD
              , X.CHNL_CD
              , X.UOM_CD
           FROM dbo.TB_CD_ITM X
          WHERE X.CHNL_CD = T1.CHNL_CD
            AND X.ITM_CD  = T1.ITM_CD
     ) X2
     OUTER APPLY
     (
         SELECT X.GD_QTY
              , X.INSP_FLG
              , X.ITM_QTY
           FROM dbo.TB_INAUD_TMP X
          WHERE X.CHNL_CD       = T1.CHNL_CD
            AND X.PUR_ORD_NO    = T1.ORD_NO
            AND X.PUR_ORD_SEQ   = T1.ORD_SEQ
            AND X.INAUD_TMP_NO  = T1.PRV_ORD_NO
            AND X.INAUD_TMP_SEQ = T1.PRV_ORD_SEQ
     ) X3
     WHERE T1.CHNL_CD = @CHNL_CD
       AND T1.CRE_DT >= @FM_DATE
       AND T1.CRE_DT < DATEADD(DAY, 1, @TO_DATE)
       AND T1.INAUD_CD = 'RGU'
       AND T1.ORD_NO IS NOT NULL
       AND X3.INSP_FLG IN ('Y', 'M');
END;
GO

/* 배포 후에도 비활성 UPDATE 트리거는 반드시 비활성 상태여야 한다. */
SELECT name, is_disabled
  FROM sys.triggers
 WHERE name IN ('INS_TB_INAUD_TMP', 'UPD_TB_INAUD_TMP', 'DEL_TB_INAUD_TMP');
GO
