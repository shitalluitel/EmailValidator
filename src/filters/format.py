import asyncio
import re

from src.filters import BaseFilter


class EmailFormatFilter(BaseFilter):
    def get_regx(self):
        return r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$"

    def filter_email(self, email: str) -> bool:
        pattern = re.compile(self.get_regx())
        return bool(pattern.match(email))

    async def filter(self, email: str) -> dict:
        email = email.rstrip(' ')
        if self.filter_email(email):
            return await super().filter(
                {
                    'email': email,
                    'valid': True
                }
            )
        return {
            'email': email,
            'valid': False
        }
