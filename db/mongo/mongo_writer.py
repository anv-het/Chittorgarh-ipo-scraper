"""
MongoDB Writer Module
Handles writing IPO data to MongoDB
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
from pymongo import MongoClient, UpdateOne
from pymongo.errors import ConnectionFailure, PyMongoError

from config import get_config
from utils.logger import get_logger

logger = get_logger('mongo_writer')


class MongoWriter:
    """
    MongoDB database writer for IPO data
    """
    
    def __init__(self):
        self.config = get_config()
        self._client: Optional[MongoClient] = None
        self._db = None
        self._collection = None
    
    def _connect(self):
        """Establish MongoDB connection"""
        if not self.config.mongo_enabled:
            logger.warning("MongoDB is disabled in configuration")
            return False
        
        try:
            self._client = MongoClient(
                self.config.mongo_uri,
                serverSelectionTimeoutMS=5000
            )
            
            # Test connection
            self._client.admin.command('ping')
            
            self._db = self._client[self.config.mongo_database]
            self._collection = self._db[self.config.mongo_collection]
            
            logger.info(f"Connected to MongoDB: {self.config.mongo_database}/{self.config.mongo_collection}")
            return True
            
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            return False
        except Exception as e:
            logger.error(f"MongoDB connection error: {e}")
            return False
    
    def _ensure_connected(self) -> bool:
        """Ensure MongoDB connection is established"""
        if self._collection is None:
            return self._connect()
        return True
    
    def insert_one(self, document: Dict[str, Any]) -> Optional[str]:
        """
        Insert a single document
        
        Args:
            document: Document to insert
            
        Returns:
            Inserted document ID or None
        """
        if not self._ensure_connected():
            return None
        
        try:
            # Add metadata
            document['_created_at'] = datetime.now()
            document['_updated_at'] = datetime.now()
            
            result = self._collection.insert_one(document)
            logger.debug(f"Inserted document: {result.inserted_id}")
            return str(result.inserted_id)
            
        except PyMongoError as e:
            logger.error(f"Failed to insert document: {e}")
            return None
    
    def insert_many(self, documents: List[Dict[str, Any]]) -> int:
        """
        Insert multiple documents
        
        Args:
            documents: List of documents to insert
            
        Returns:
            Number of inserted documents
        """
        if not documents:
            return 0
        
        if not self._ensure_connected():
            return 0
        
        try:
            # Add metadata to all documents
            now = datetime.now()
            for doc in documents:
                doc['_created_at'] = now
                doc['_updated_at'] = now
            
            result = self._collection.insert_many(documents)
            count = len(result.inserted_ids)
            logger.info(f"Inserted {count} documents")
            return count
            
        except PyMongoError as e:
            logger.error(f"Failed to insert documents: {e}")
            return 0
    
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
        
        try:
            now = datetime.now()
            document['_updated_at'] = now
            
            result = self._collection.update_one(
                {'ipo_id': ipo_id},
                {
                    '$set': document,
                    '$setOnInsert': {'_created_at': now}
                },
                upsert=True
            )
            
            if result.upserted_id:
                logger.debug(f"Inserted new IPO: {ipo_id}")
            else:
                logger.debug(f"Updated IPO: {ipo_id}")
            
            return True
            
        except PyMongoError as e:
            logger.error(f"Failed to upsert IPO {ipo_id}: {e}")
            return False
    
    def upsert_many(self, documents: List[Dict[str, Any]], key_field: str = 'ipo_id') -> int:
        """
        Upsert multiple documents based on key field
        
        Args:
            documents: List of documents
            key_field: Field to use as unique key
            
        Returns:
            Number of modified/inserted documents
        """
        if not documents:
            return 0
        
        if not self._ensure_connected():
            return 0
        
        try:
            now = datetime.now()
            operations = []
            
            for doc in documents:
                key_value = doc.get(key_field)
                if key_value is None:
                    continue
                
                doc['_updated_at'] = now
                
                operations.append(UpdateOne(
                    {key_field: key_value},
                    {
                        '$set': doc,
                        '$setOnInsert': {'_created_at': now}
                    },
                    upsert=True
                ))
            
            if operations:
                result = self._collection.bulk_write(operations)
                count = result.upserted_count + result.modified_count
                logger.info(f"Upserted {count} documents (inserted: {result.upserted_count}, modified: {result.modified_count})")
                return count
            
            return 0
            
        except PyMongoError as e:
            logger.error(f"Failed to upsert documents: {e}")
            return 0
    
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
            return self._collection.find_one({'ipo_id': ipo_id})
        except PyMongoError as e:
            logger.error(f"Failed to find IPO {ipo_id}: {e}")
            return None
    
    def find_all(self, limit: int = 0) -> List[Dict]:
        """
        Find all documents
        
        Args:
            limit: Maximum documents to return (0 for all)
            
        Returns:
            List of documents
        """
        if not self._ensure_connected():
            return []
        
        try:
            cursor = self._collection.find().sort('_created_at', -1)
            if limit > 0:
                cursor = cursor.limit(limit)
            return list(cursor)
        except PyMongoError as e:
            logger.error(f"Failed to find documents: {e}")
            return []
    
    def count(self) -> int:
        """Get total document count"""
        if not self._ensure_connected():
            return 0
        
        try:
            return self._collection.count_documents({})
        except PyMongoError as e:
            logger.error(f"Failed to count documents: {e}")
            return 0
    
    def close(self):
        """Close MongoDB connection"""
        if self._client:
            self._client.close()
            self._client = None
            self._collection = None
            logger.debug("MongoDB connection closed")


# Global instance
_mongo_writer: Optional[MongoWriter] = None


def get_mongo_writer() -> MongoWriter:
    """Get MongoDB writer instance"""
    global _mongo_writer
    if _mongo_writer is None:
        _mongo_writer = MongoWriter()
    return _mongo_writer


def save_to_mongo(documents: List[Dict], key_field: str = 'ipo_id') -> int:
    """
    Convenience function to save documents to MongoDB
    
    Args:
        documents: Documents to save
        key_field: Field to use as unique key
        
    Returns:
        Number of saved documents
    """
    config = get_config()
    if not config.save_to_mongo:
        logger.debug("MongoDB saving is disabled")
        return 0
    
    writer = get_mongo_writer()
    return writer.upsert_many(documents, key_field)


if __name__ == '__main__':
    # Test MongoDB connection
    writer = get_mongo_writer()
    
    if writer._connect():
        print(f"Connected! Document count: {writer.count()}")
        writer.close()
    else:
        print("Failed to connect to MongoDB")
