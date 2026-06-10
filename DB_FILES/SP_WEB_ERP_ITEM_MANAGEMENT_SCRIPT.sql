-- ============================================================
-- ERP PORTAL - ITEM MANAGEMENT STORED PROCEDURES
-- Compatible: SQL Server 2008
-- Uses: FIN_CAT (master) and FIN_ITEM (detail) tables
-- ============================================================

USE [NAHSL2526]
GO

-- ============================================================
-- SP: usp_ERP_SearchItems
-- Live search by ITEM_ID or ITEM_TITLE
-- ============================================================
IF OBJECT_ID('dbo.usp_ERP_SearchItems') IS NOT NULL
    DROP PROCEDURE dbo.usp_ERP_SearchItems
GO

CREATE PROCEDURE [dbo].[usp_ERP_SearchItems]
    @SearchTerm  NVARCHAR(100),
    @SearchBy    VARCHAR(20) = 'TITLE',  -- 'ID' or 'TITLE'
    @MaxRows     INT         = 20
AS
BEGIN
    SET NOCOUNT ON

    -- Cap results to prevent data dumps
    IF @MaxRows > 100 SET @MaxRows = 100

    IF @SearchBy = 'ID'
    BEGIN
        SELECT TOP (@MaxRows)
            i.ITEM_ID,
            i.ITEM_TITLE,
            i.ITEM_SHORT,
            i.manualid,
            i.barcodeid,
            i.BARCODEID_WS,
            i.SALES_RATE,
            i.COST_RATE,
            i.REMARKS,
            c.ITEM_TITLE AS CAT_TITLE
        FROM [dbo].[FIN_ITEM] i
        LEFT JOIN [dbo].[FIN_CAT] c ON c.ITEM_ID = i.CAT_ID
        WHERE i.ITEM_ID LIKE @SearchTerm + '%'
        ORDER BY i.ITEM_ID
    END
    ELSE
    BEGIN
        SELECT TOP (@MaxRows)
            i.ITEM_ID,
            i.ITEM_TITLE,
            i.ITEM_SHORT,
            i.manualid,
            i.barcodeid,
            i.BARCODEID_WS,
            i.SALES_RATE,
            i.COST_RATE,
            i.REMARKS,
            c.ITEM_TITLE AS CAT_TITLE
        FROM [dbo].[FIN_ITEM] i
        LEFT JOIN [dbo].[FIN_CAT] c ON c.ITEM_ID = i.CAT_ID
        WHERE i.ITEM_TITLE LIKE '%' + @SearchTerm + '%'
        ORDER BY i.ITEM_TITLE
    END
END
GO

-- ============================================================
-- SP: usp_ERP_GetItem
-- Retrieves single item by ITEM_ID
-- ============================================================
IF OBJECT_ID('dbo.usp_ERP_GetItem') IS NOT NULL
    DROP PROCEDURE dbo.usp_ERP_GetItem
GO

CREATE PROCEDURE [dbo].[usp_ERP_GetItem]
    @ItemId NVARCHAR(50)
AS
BEGIN
    SET NOCOUNT ON
    SELECT
        i.ITEM_ID,
        i.ITEM_TITLE,
        i.ITEM_SHORT,
        i.manualid,
        i.barcodeid,
        i.BARCODEID_WS,
        i.SALES_RATE,
        i.COST_RATE,
        i.REMARKS,
        i.CAT_ID,
        c.ITEM_TITLE AS CAT_TITLE
    FROM [dbo].[FIN_ITEM] i
    LEFT JOIN [dbo].[FIN_CAT] c ON c.ITEM_ID = i.CAT_ID
    WHERE i.ITEM_ID = @ItemId
END
GO

-- ============================================================
-- SP: usp_ERP_SaveItem
-- Inserts a new item with duplicate barcode check
-- ============================================================
IF OBJECT_ID('dbo.usp_ERP_SaveItem') IS NOT NULL
    DROP PROCEDURE dbo.usp_ERP_SaveItem
GO

CREATE PROCEDURE [dbo].[usp_ERP_SaveItem]
    @ItemId      NVARCHAR(50),
    @ItemTitle   NVARCHAR(200),
    @ItemShort   NVARCHAR(50),
    @ManualId    NVARCHAR(50),
    @BarcodeId   NVARCHAR(100),
    @BarcodeWS   NVARCHAR(100),
    @SalesRate   DECIMAL(18,2),
    @CostRate    DECIMAL(18,2),
    @Remarks     NVARCHAR(500),
    @CatId       NVARCHAR(50),
    @UserId      INT,
    @IpAddress   VARCHAR(45)
AS
BEGIN
    SET NOCOUNT ON
    BEGIN TRANSACTION

    BEGIN TRY
        -- Validate required fields
        IF LTRIM(RTRIM(ISNULL(@ItemId,'')))    = '' RAISERROR('ITEM_ID is required.',    16, 1)
        IF LTRIM(RTRIM(ISNULL(@ItemShort,''))) = '' RAISERROR('ITEM_SHORT is required.', 16, 1)

        -- Check for duplicate ITEM_ID
        IF EXISTS (SELECT 1 FROM [dbo].[FIN_ITEM] WHERE ITEM_ID = @ItemId)
            RAISERROR('ITEM_ID already exists. Use update.', 16, 1)

        -- Check barcode uniqueness (if provided)
        IF LTRIM(RTRIM(ISNULL(@BarcodeId,''))) <> ''
        BEGIN
            IF EXISTS (SELECT 1 FROM [dbo].[FIN_ITEM] WHERE barcodeid = @BarcodeId)
                RAISERROR('Barcode ID already exists.', 16, 1)
        END

        -- Check wholesale barcode uniqueness (if provided)
        IF LTRIM(RTRIM(ISNULL(@BarcodeWS,''))) <> ''
        BEGIN
            IF EXISTS (SELECT 1 FROM [dbo].[FIN_ITEM] WHERE BARCODEID_WS = @BarcodeWS)
                RAISERROR('Wholesale Barcode already exists.', 16, 1)
        END

        -- Insert record
        INSERT INTO [dbo].[FIN_ITEM]
            (ITEM_ID, ITEM_TITLE, ITEM_SHORT, manualid, barcodeid,
             BARCODEID_WS, SALES_RATE, COST_RATE, REMARKS, CAT_ID)
        VALUES
            (@ItemId, @ItemTitle, @ItemShort, @ManualId, @BarcodeId,
             @BarcodeWS, @SalesRate, @CostRate, @Remarks, @CatId)

        -- Audit log
        INSERT INTO [dbo].[ERP_AUDIT_LOG]
            ([USER_ID],[ACTION],[MODULE],[RECORD_ID],
             [NEW_VALUES],[IP_ADDRESS],[STATUS])
        VALUES (
            @UserId, 'ADD', 'ITEMS', @ItemId,
            '{"ITEM_ID":"' + ISNULL(@ItemId,'') + '","ITEM_TITLE":"' + ISNULL(@ItemTitle,'') + '"}',
            @IpAddress, 'SUCCESS'
        )

        COMMIT TRANSACTION
        SELECT 1 AS RESULT, 'Item saved successfully.' AS MSG
    END TRY
    BEGIN CATCH
        ROLLBACK TRANSACTION
        SELECT 0 AS RESULT, ERROR_MESSAGE() AS MSG
    END CATCH
END
GO

-- ============================================================
-- SP: usp_ERP_UpdateItem
-- Updates an existing item
-- ============================================================
IF OBJECT_ID('dbo.usp_ERP_UpdateItem') IS NOT NULL
    DROP PROCEDURE dbo.usp_ERP_UpdateItem
GO

CREATE PROCEDURE [dbo].[usp_ERP_UpdateItem]
    @ItemId      NVARCHAR(50),
    @ItemTitle   NVARCHAR(200),
    @ItemShort   NVARCHAR(50),
    @ManualId    NVARCHAR(50),
    @BarcodeId   NVARCHAR(100),
    @BarcodeWS   NVARCHAR(100),
    @SalesRate   DECIMAL(18,2),
    @CostRate    DECIMAL(18,2),
    @Remarks     NVARCHAR(500),
    @CatId       NVARCHAR(50),
    @UserId      INT,
    @IpAddress   VARCHAR(45)
AS
BEGIN
    SET NOCOUNT ON
    BEGIN TRANSACTION

    BEGIN TRY
        -- Capture old values for audit
        DECLARE @OldTitle    NVARCHAR(200)
        DECLARE @OldBarcode  NVARCHAR(100)
        DECLARE @OldBarcodeW NVARCHAR(100)
        DECLARE @OldSales    DECIMAL(18,2)
        DECLARE @OldCost     DECIMAL(18,2)

        SELECT
            @OldTitle    = ITEM_TITLE,
            @OldBarcode  = barcodeid,
            @OldBarcodeW = BARCODEID_WS,
            @OldSales    = SALES_RATE,
            @OldCost     = COST_RATE
        FROM [dbo].[FIN_ITEM]
        WHERE ITEM_ID = @ItemId

        IF @@ROWCOUNT = 0 RAISERROR('Item not found.', 16, 1)

        -- Barcode uniqueness check (exclude self)
        IF LTRIM(RTRIM(ISNULL(@BarcodeId,''))) <> ''
        BEGIN
            IF EXISTS (
                SELECT 1 FROM [dbo].[FIN_ITEM]
                WHERE barcodeid = @BarcodeId AND ITEM_ID <> @ItemId
            )
                RAISERROR('Barcode ID already used by another item.', 16, 1)
        END

        IF LTRIM(RTRIM(ISNULL(@BarcodeWS,''))) <> ''
        BEGIN
            IF EXISTS (
                SELECT 1 FROM [dbo].[FIN_ITEM]
                WHERE BARCODEID_WS = @BarcodeWS AND ITEM_ID <> @ItemId
            )
                RAISERROR('Wholesale Barcode already used by another item.', 16, 1)
        END

        -- Perform update
        UPDATE [dbo].[FIN_ITEM]
        SET
            ITEM_TITLE   = @ItemTitle,
            ITEM_SHORT   = @ItemShort,
            manualid     = @ManualId,
            barcodeid    = @BarcodeId,
            BARCODEID_WS = @BarcodeWS,
            SALES_RATE   = @SalesRate,
            COST_RATE    = @CostRate,
            REMARKS      = @Remarks,
            CAT_ID       = @CatId
        WHERE ITEM_ID = @ItemId

        -- Audit with old and new values
        INSERT INTO [dbo].[ERP_AUDIT_LOG]
            ([USER_ID],[ACTION],[MODULE],[RECORD_ID],[OLD_VALUES],[NEW_VALUES],[IP_ADDRESS],[STATUS])
        VALUES (
            @UserId, 'EDIT', 'ITEMS', @ItemId,
            '{"ITEM_TITLE":"' + ISNULL(@OldTitle,'') + '","SALES_RATE":' + CAST(ISNULL(@OldSales,0) AS VARCHAR) + '}',
            '{"ITEM_TITLE":"' + ISNULL(@ItemTitle,'') + '","SALES_RATE":' + CAST(ISNULL(@SalesRate,0) AS VARCHAR) + '}',
            @IpAddress, 'SUCCESS'
        )

        COMMIT TRANSACTION
        SELECT 1 AS RESULT, 'Item updated successfully.' AS MSG
    END TRY
    BEGIN CATCH
        ROLLBACK TRANSACTION
        SELECT 0 AS RESULT, ERROR_MESSAGE() AS MSG
    END CATCH
END
GO

-- ============================================================
-- SP: usp_ERP_GetCategories
-- Returns all categories from FIN_CAT
-- ============================================================
IF OBJECT_ID('dbo.usp_ERP_GetCategories') IS NOT NULL
    DROP PROCEDURE dbo.usp_ERP_GetCategories
GO

CREATE PROCEDURE [dbo].[usp_ERP_GetCategories]
    @SearchTerm NVARCHAR(100) = ''
AS
BEGIN
    SET NOCOUNT ON
    SELECT TOP 50
        ITEM_ID,
        ITEM_TITLE
    FROM [dbo].[FIN_CAT]
    WHERE ITEM_TITLE LIKE '%' + @SearchTerm + '%'
    ORDER BY ITEM_TITLE
END
GO

PRINT 'Item management stored procedures created successfully.'
GO