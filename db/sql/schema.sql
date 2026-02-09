-- SQL Server Schema for Chittorgarh IPO Data
-- Database: WEB_SCRAPING

-- Create IPO main table
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='chittorgarh_ipo_data' AND xtype='U')
CREATE TABLE chittorgarh_ipo_data (
    id INT IDENTITY(1,1) PRIMARY KEY,
    ipo_id INT UNIQUE NOT NULL,
    company_name NVARCHAR(255) NOT NULL,
    company_url NVARCHAR(500),
    
    -- Dates
    open_date DATE,
    close_date DATE,
    listing_date DATE,
    
    -- Pricing
    issue_price NVARCHAR(100),
    price_band_min DECIMAL(18,2),
    price_band_max DECIMAL(18,2),
    
    -- Issue details
    issue_amount_cr DECIMAL(18,2),
    market_cap NVARCHAR(100),
    lot_size INT,
    
    -- Exchange
    listing_at NVARCHAR(100),
    
    -- Lead Manager
    lead_manager NVARCHAR(500),
    lead_manager_url NVARCHAR(500),
    
    -- Logo
    logo_url NVARCHAR(500),
    logo_local_path NVARCHAR(500),
    
    -- IPO Status
    status NVARCHAR(50), -- Upcoming, Open, Closed, Listed
    
    -- Raw JSON data
    raw_data NVARCHAR(MAX),
    
    -- Timestamps
    created_at DATETIME DEFAULT GETDATE(),
    updated_at DATETIME DEFAULT GETDATE(),
    
    -- Indexes
    INDEX idx_company_name (company_name),
    INDEX idx_open_date (open_date),
    INDEX idx_status (status)
);

-- Create IPO details table (for detailed scraped data)
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='chittorgarh_ipo_details' AND xtype='U')
CREATE TABLE chittorgarh_ipo_details (
    id INT IDENTITY(1,1) PRIMARY KEY,
    ipo_id INT NOT NULL,
    
    -- Company info
    intro NVARCHAR(MAX),
    about_company NVARCHAR(MAX), -- JSON
    
    -- IPO details
    reservation NVARCHAR(MAX), -- JSON
    lot_size_details NVARCHAR(MAX), -- JSON
    
    -- Financials
    company_financials NVARCHAR(MAX), -- JSON
    kpi NVARCHAR(MAX), -- JSON
    
    -- Review
    ipo_review NVARCHAR(MAX), -- JSON
    
    -- Registrar & Lead Manager
    registrar NVARCHAR(MAX), -- JSON
    lead_managers NVARCHAR(MAX), -- JSON
    
    -- Contact
    contact_details NVARCHAR(MAX), -- JSON
    
    -- Anchor Investors
    anchor_investors NVARCHAR(MAX), -- JSON
    
    -- Shares
    shares_offered NVARCHAR(MAX), -- JSON
    
    -- Timestamps
    created_at DATETIME DEFAULT GETDATE(),
    updated_at DATETIME DEFAULT GETDATE(),
    
    CONSTRAINT FK_ipo_details_ipo FOREIGN KEY (ipo_id) 
        REFERENCES chittorgarh_ipo_data(ipo_id)
);

-- Create subscription data table
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='chittorgarh_ipo_subscription' AND xtype='U')
CREATE TABLE chittorgarh_ipo_subscription (
    id INT IDENTITY(1,1) PRIMARY KEY,
    ipo_id INT NOT NULL,
    
    -- Overall subscription
    overall_subscription DECIMAL(10,4),
    subscription_day INT,
    subscription_timestamp DATETIME,
    
    -- Category-wise subscription
    anchor_subscription DECIMAL(10,4),
    qib_subscription DECIMAL(10,4),
    nii_subscription DECIMAL(10,4),
    nii_big_subscription DECIMAL(10,4),
    nii_small_subscription DECIMAL(10,4),
    retail_subscription DECIMAL(10,4),
    
    -- Day-wise data (JSON)
    day_wise_data NVARCHAR(MAX),
    
    -- Shares details (JSON)
    shares_details NVARCHAR(MAX),
    
    -- Timestamps
    created_at DATETIME DEFAULT GETDATE(),
    updated_at DATETIME DEFAULT GETDATE(),
    
    CONSTRAINT FK_subscription_ipo FOREIGN KEY (ipo_id) 
        REFERENCES chittorgarh_ipo_data(ipo_id),
    
    INDEX idx_ipo_subscription (ipo_id, subscription_timestamp)
);

-- Create scraping log table
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='chittorgarh_scraping_log' AND xtype='U')
CREATE TABLE chittorgarh_scraping_log (
    id INT IDENTITY(1,1) PRIMARY KEY,
    run_type NVARCHAR(50), -- list_fetch, detail_fetch, subscription_fetch
    started_at DATETIME,
    completed_at DATETIME,
    total_records INT,
    new_records INT,
    updated_records INT,
    failed_records INT,
    status NVARCHAR(20), -- success, partial, failed
    error_message NVARCHAR(MAX),
    
    INDEX idx_scraping_log_time (started_at)
);

-- Stored procedure to upsert IPO data
IF EXISTS (SELECT * FROM sys.objects WHERE type = 'P' AND name = 'usp_upsert_ipo')
    DROP PROCEDURE usp_upsert_ipo;
GO

CREATE PROCEDURE usp_upsert_ipo
    @ipo_id INT,
    @company_name NVARCHAR(255),
    @company_url NVARCHAR(500),
    @open_date DATE,
    @close_date DATE,
    @listing_date DATE,
    @issue_price NVARCHAR(100),
    @issue_amount_cr DECIMAL(18,2),
    @listing_at NVARCHAR(100),
    @lead_manager NVARCHAR(500),
    @logo_url NVARCHAR(500),
    @raw_data NVARCHAR(MAX)
AS
BEGIN
    SET NOCOUNT ON;
    
    MERGE chittorgarh_ipo_data AS target
    USING (SELECT @ipo_id AS ipo_id) AS source
    ON target.ipo_id = source.ipo_id
    WHEN MATCHED THEN
        UPDATE SET
            company_name = @company_name,
            company_url = @company_url,
            open_date = @open_date,
            close_date = @close_date,
            listing_date = @listing_date,
            issue_price = @issue_price,
            issue_amount_cr = @issue_amount_cr,
            listing_at = @listing_at,
            lead_manager = @lead_manager,
            logo_url = @logo_url,
            raw_data = @raw_data,
            updated_at = GETDATE()
    WHEN NOT MATCHED THEN
        INSERT (ipo_id, company_name, company_url, open_date, close_date, listing_date,
                issue_price, issue_amount_cr, listing_at, lead_manager, logo_url, raw_data)
        VALUES (@ipo_id, @company_name, @company_url, @open_date, @close_date, @listing_date,
                @issue_price, @issue_amount_cr, @listing_at, @lead_manager, @logo_url, @raw_data);
END
GO

PRINT 'Schema created successfully!';
