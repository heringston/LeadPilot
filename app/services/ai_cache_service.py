import json
import hashlib

from datetime import datetime, timezone, timedelta

from sqlalchemy.orm import Session

from app.models.ai_cache import AICache

def generate_hash_key(data : dict):

    serialized_data = json.dumps(
        data,
        sort_keys=True,
        separators=("," , ":")
    )

    return hashlib.sha256(serialized_data.encode("utf-8")).hexdigest()


def get_cached_response(db : Session , cache_key : str):

    cached_entry = (db.query(AICache)
                    .filter(AICache.cache_key == cache_key)
                    .first())

    if not cached_entry:
        return None

    if cached_entry.expires_at <= datetime.now(timezone.utc):
        db.delete(cached_entry)
        db.commit()
        return None

    return cached_entry.response


def save_cached_entry(
    db : Session,
    cache_key : str,
    operation : str,
    response  : dict,
    ttl_minutes : int = 60
):

    cached_entry = AICache(
        cache_key = cache_key,
        operation = operation,
        response = response,
        expires_at = datetime.now(timezone.utc) + timedelta(minutes = ttl_minutes)
    )

    db.add(cached_entry)
    db.commit()

