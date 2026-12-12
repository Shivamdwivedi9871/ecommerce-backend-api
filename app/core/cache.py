import redis

redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def clear_product_cache():
    try:
        for key in redis_client.scan_iter("products:*"):
            redis_client.delete(key)
    except Exception:
        pass