"""
SQL Server Writer Module
Handles writing IPO data to SQL Server
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import json

from config import get_config
from utils.logger import get_logger

logger = get_logger('sql_writer')

# Try to import pyodbc (optional dependency)
try:
    import pyodbc
    HAS_PYODBC = True
except ImportError:
    HAS_PYODBC = False
    logger.warning("pyodbc not installed. SQL Server support disabled.")


class SQLWriter:
    """
    SQL Server database writer for IPO data
    """
    
    def __init__(self):
        self.config = get_config()
        self._connection = None
        self._cursor = None
    
    def _get_connection_string(self) -> str:
        """Build connection string"""
        return (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={self.config.sql_host},{self.config.sql_port};"
            f"DATABASE={self.config.sql_database};"
            f"UID={self.config.sql_user};"
            f"PWD={self.config.sql_password};"
            f"TrustServerCertificate=yes;"
        )
    
    def _connect(self) -> bool:
        """Establish SQL Server connection"""
        if not HAS_PYODBC:
            logger.error("pyodbc not installed")
            return False
        
        if not self.config.sql_enabled:
            logger.warning("SQL Server is disabled in configuration")
            return False
        
        try:
            conn_str = self._get_connection_string()
            self._connection = pyodbc.connect(conn_str, timeout=10)
            self._cursor = self._connection.cursor()
            
            logger.info(f"Connected to SQL Server: {self.config.sql_database}/{self.config.sql_table}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to SQL Server: {e}")
            return False
    
    def _ensure_connected(self) -> bool:
        """Ensure SQL connection is established"""
        if self._connection is None:
            return self._connect()
        return True
    
    def _ensure_table_exists(self):
        """Create table if it doesn't exist"""
        if not self._ensure_connected():
            return
        
        create_table_sql = f"""
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='{self.config.sql_table}' AND xtype='U')
        CREATE TABLE {self.config.sql_table} (
            id INT IDENTITY(1,1) PRIMARY KEY,
            ipo_id INT UNIQUE,
            company_name NVARCHAR(255),
            company_url NVARCHAR(500),
            open_date DATE,
            close_date DATE,
            listing_date DATE,
            issue_price NVARCHAR(100),
            issue_amount_cr DECIMAL(18,2),
            listing_at NVARCHAR(100),
            lead_manager NVARCHAR(500),
            logo_url NVARCHAR(500),
            raw_data NVARCHAR(MAX),
            created_at DATETIME DEFAULT GETDATE(),
            updated_at DATETIME DEFAULT GETDATE()
        )
        """
        
        try:
            self._cursor.execute(create_table_sql)
            self._connection.commit()
            logger.debug("Table check/creation completed")
        except Exception as e:
            logger.error(f"Failed to create table: {e}")
    
    def insert_one(self, document: Dict[str, Any]) -> bool:
        """
        Insert a single document
        
        Args:
            document: Document to insert
            
        Returns:
            True if successful
        """
        if not self._ensure_connected():
            return False
        
        self._ensure_table_exists()
        
        try:
            sql = f"""
            INSERT INTO {self.config.sql_table}
            (ipo_id, company_name, company_url, open_date, close_date, listing_date,
             issue_price, issue_amount_cr, listing_at, lead_manager, logo_url, raw_data)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            self._cursor.execute(sql, (
                document.get('ipo_id'),
                document.get('company_name'),
                document.get('company_url'),
                document.get('open_date'),
                document.get('close_date'),
                document.get('listing_date'),
                document.get('issue_price'),
                document.get('issue_amount_cr'),
                document.get('listing_at'),
                document.get('lead_manager'),
                document.get('logo_url'),
                json.dumps(document, ensure_ascii=False, default=str)
            ))
            
            self._connection.commit()
            logger.debug(f"Inserted IPO: {document.get('ipo_id')}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to insert document: {e}")
            self._connection.rollback()
            return False
    
    def upsert_by_ipo_id(self, ipo_id: int, document: Dict[str, Any]) -> bool:
        """
        Upsert document by IPO ID
        
        Args:
            ipo_id: IPO ID
            document: Document to upsert
            
        Returns:
            True if successful
        """
        if not self._ensure_connected():
            return False
        
        self._ensure_table_exists()
        
        try:
            # Check if exists
            self._cursor.execute(
                f"SELECT id FROM {self.config.sql_table} WHERE ipo_id = ?",
                (ipo_id,)
            )
            
            exists = self._cursor.fetchone()
            
            if exists:
                # Update
                sql = f"""
                UPDATE {self.config.sql_table}
                SET company_name = ?, company_url = ?, open_date = ?, close_date = ?,
                    listing_date = ?, issue_price = ?, issue_amount_cr = ?,
                    listing_at = ?, lead_manager = ?, logo_url = ?,
                    raw_data = ?, updated_at = GETDATE()
                WHERE ipo_id = ?
                """
                
                self._cursor.execute(sql, (
                    document.get('company_name'),
                    document.get('company_url'),
                    document.get('open_date'),
                    document.get('close_date'),
                    document.get('listing_date'),
                    document.get('issue_price'),
                    document.get('issue_amount_cr'),
                    document.get('listing_at'),
                    document.get('lead_manager'),
                    document.get('logo_url'),
                    json.dumps(document, ensure_ascii=False, default=str),
                    ipo_id
                ))
            else:
                # Insert
                return self.insert_one(document)
            
            self._connection.commit()
            logger.debug(f"Upserted IPO: {ipo_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to upsert IPO {ipo_id}: {e}")
            self._connection.rollback()
            return False
    
    def upsert_many(self, documents: List[Dict[str, Any]]) -> int:
        """
        Upsert multiple documents
        
        Args:
            documents: List of documents
            
        Returns:
            Number of successful operations
        """
        if not documents:
            return 0
        
        count = 0
        for doc in documents:
            ipo_id = doc.get('ipo_id')
            if ipo_id and self.upsert_by_ipo_id(ipo_id, doc):
                count += 1
        
        logger.info(f"Upserted {count}/{len(documents)} documents to SQL Server")
        return count
    
    def find_by_ipo_id(self, ipo_id: int) -> Optional[Dict]:
        """
        Find document by IPO ID
        
        Args:
            ipo_id: IPO ID
            
        Returns:
            Document or None
        """
        if not self._ensure_connected():
            return None
        
        try:
            self._cursor.execute(
                f"SELECT raw_data FROM {self.config.sql_table} WHERE ipo_id = ?",
                (ipo_id,)
            )
            
            row = self._cursor.fetchone()
            if row and row[0]:
                return json.loads(row[0])
            return None
            
        except Exception as e:
            logger.error(f"Failed to find IPO {ipo_id}: {e}")
            return None
    
    def count(self) -> int:
        """Get total document count"""
        if not self._ensure_connected():
            return 0
        
        try:
            self._cursor.execute(f"SELECT COUNT(*) FROM {self.config.sql_table}")
            row = self._cursor.fetchone()
            return row[0] if row else 0
        except Exception as e:
            logger.error(f"Failed to count documents: {e}")
            return 0
    
    def close(self):
        """Close SQL connection"""
        if self._cursor:
            self._cursor.close()
            self._cursor = None
        if self._connection:
            self._connection.close()
            self._connection = None
        logger.debug("SQL connection closed")


# Global instance
_sql_writer: Optional[SQLWriter] = None


def get_sql_writer() -> SQLWriter:
    """Get SQL writer instance"""
    global _sql_writer
    if _sql_writer is None:
        _sql_writer = SQLWriter()
    return _sql_writer


def save_to_sql(documents: List[Dict]) -> int:
    """
    Convenience function to save documents to SQL Server
    
    Args:
        documents: Documents to save
        
    Returns:
        Number of saved documents
    """
    config = get_config()
    if not config.save_to_sql:
        logger.debug("SQL Server saving is disabled")
        return 0
    
    writer = get_sql_writer()
    return writer.upsert_many(documents)


if __name__ == '__main__':
    # Test SQL connection
    writer = get_sql_writer()
    
    if writer._connect():
        print(f"Connected! Document count: {writer.count()}")
        writer.close()
    else:
        print("Failed to connect to SQL Server")
