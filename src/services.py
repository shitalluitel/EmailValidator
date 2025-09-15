import asyncio
from typing import List, Any

from src.filters.dns import DNSFilter
from src.filters.format import EmailFormatFilter
from src.filters.smtp import SMTPFilter


class EmailFilterService:
    def get_filters(self):
        """
        Order of execution of this filter classes is from right to left.

        Example:
            if we return SMTPFilter, DNSFilter from this
            DNSFilter will be executed first and then SMTPFilter at last
        """
        return SMTPFilter, DNSFilter, EmailFormatFilter,

    def set_next_filter(self):
        filters = self.get_filters()
        next_filter = None
        for _filter in filters:
            if next_filter is None:
                next_filter = _filter()
            else:
                next_filter = _filter().set_next(next_filter)
        return next_filter

    @staticmethod
    async def execute(emails: List[str], initial_filter) -> Any:
        tasks = [asyncio.create_task(initial_filter.filter(email)) for email in emails]
        return await asyncio.gather(*tasks)
