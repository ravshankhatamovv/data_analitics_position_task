import json


class AnalyticsCache:

    def __init__(self, redis):
        self.redis = redis

    async def get_version(self):
        version = await self.redis.get("analytics:version")
        return int(version or 0)

    async def get_or_set(self, metric, from_date, to_date, ttl, fetch_func):

        version = await self.get_version()

        key = f"analytics:v{version}:{metric}:{from_date}:{to_date}"

        cached = await self.redis.get(key)
        if cached:
            return json.loads(cached)

        data = await fetch_func()

        await self.redis.set(key, json.dumps(data), ex=ttl)
        return data