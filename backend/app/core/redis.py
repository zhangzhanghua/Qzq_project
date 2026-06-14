import redis
from typing import Optional
from .config import settings


class RedisClient:
    def __init__(self):
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
    
    def get(self, key: str) -> Optional[str]:
        return self.redis.get(key)
    
    def set(self, key: str, value: str, ex: Optional[int] = None):
        self.redis.set(key, value, ex=ex)
    
    def delete(self, key: str):
        self.redis.delete(key)
    
    def exists(self, key: str) -> bool:
        return self.redis.exists(key)
    
    def incr(self, key: str) -> int:
        return self.redis.incr(key)
    
    def decr(self, key: str) -> int:
        return self.redis.decr(key)
    
    def setex(self, key: str, time: int, value: str):
        self.redis.setex(key, time, value)
    
    def lpush(self, key: str, *values):
        self.redis.lpush(key, *values)
    
    def rpop(self, key: str) -> Optional[str]:
        return self.redis.rpop(key)
    
    def publish(self, channel: str, message: str):
        self.redis.publish(channel, message)
    
    def subscribe(self, *channels: str):
        pubsub = self.redis.pubsub()
        pubsub.subscribe(*channels)
        return pubsub


redis_client = RedisClient()
