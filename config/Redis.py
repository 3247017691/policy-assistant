import redis

from config import config_manager
from common import *


redis_client = redis.Redis(
    host=config_manager.get(REDIS_HOST),
    port=config_manager.get(REDIS_PORT),
    password=config_manager.get(REDIS_PASSWORD),
    db=config_manager.get(REDIS_DB, 0),
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=3,
    health_check_interval=30,
)
