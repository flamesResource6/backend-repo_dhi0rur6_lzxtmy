import os
from typing import Any, Dict, List, Optional
from datetime import datetime
from pymongo import MongoClient

# Environment variables (provided by platform)
DATABASE_URL = os.getenv("DATABASE_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "appdb")

_client: Optional[MongoClient] = None
_db = None

try:
    _client = MongoClient(DATABASE_URL, serverSelectionTimeoutMS=3000)
    # Will raise if cannot connect
    _client.admin.command('ping')
    _db = _client[DATABASE_NAME]
except Exception:
    _client = None
    _db = None

# Public handle to use in routes
db = _db


def _add_timestamps(data: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.utcnow()
    data.setdefault("created_at", now)
    data.setdefault("updated_at", now)
    return data


def create_document(collection_name: str, data: Dict[str, Any]) -> str:
    if db is None:
        raise RuntimeError("Database not initialized")
    data = _add_timestamps(data.copy())
    result = db[collection_name].insert_one(data)
    return str(result.inserted_id)


def get_documents(collection_name: str, filter_dict: Dict[str, Any] = None, limit: int = 50) -> List[Dict[str, Any]]:
    if db is None:
        raise RuntimeError("Database not initialized")
    filter_dict = filter_dict or {}
    cursor = db[collection_name].find(filter_dict).limit(limit)
    docs = []
    for d in cursor:
        d["id"] = str(d.pop("_id"))
        docs.append(d)
    return docs


def get_document_by_id(collection_name: str, doc_id: str) -> Optional[Dict[str, Any]]:
    if db is None:
        raise RuntimeError("Database not initialized")
    from bson import ObjectId
    doc = db[collection_name].find_one({"_id": ObjectId(doc_id)})
    if not doc:
        return None
    doc["id"] = str(doc.pop("_id"))
    return doc


def update_document(collection_name: str, doc_id: str, data: Dict[str, Any]) -> bool:
    if db is None:
        raise RuntimeError("Database not initialized")
    from bson import ObjectId
    data = data.copy()
    data["updated_at"] = datetime.utcnow()
    result = db[collection_name].update_one({"_id": ObjectId(doc_id)}, {"$set": data})
    return result.modified_count > 0


def delete_document(collection_name: str, doc_id: str) -> bool:
    if db is None:
        raise RuntimeError("Database not initialized")
    from bson import ObjectId
    result = db[collection_name].delete_one({"_id": ObjectId(doc_id)})
    return result.deleted_count > 0
