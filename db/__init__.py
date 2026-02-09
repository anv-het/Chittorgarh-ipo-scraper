"""
DB module initialization
"""

from db.mongo.mongo_writer import MongoWriter, get_mongo_writer, save_to_mongo
from db.sql.sql_writer import SQLWriter, get_sql_writer, save_to_sql

__all__ = [
    # MongoDB
    'MongoWriter',
    'get_mongo_writer',
    'save_to_mongo',
    
    # SQL Server
    'SQLWriter',
    'get_sql_writer',
    'save_to_sql',
]
