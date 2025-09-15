from abc import abstractmethod


class BaseFilter:
    _next_filter = None

    def set_next(self, filter):
        self._next_filter = filter
        return self

    @abstractmethod
    async def filter(self, data: str | dict) -> str | dict:
        if self._next_filter:
            return await self._next_filter.filter(data)
        return data
