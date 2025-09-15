import smtplib
from typing import Dict

from src.filters import BaseFilter
from src.settings import settings


class SMTPFilter(BaseFilter):
    def __init__(self, timeout: int = 3):
        self.timeout = timeout
        self.debug_level = 0

    @staticmethod
    def _error_response(reason: str, response) -> Dict[str, any]:
        return {
            'valid': False,
            'code': response[0],
            'step': 'exception'
        }

    @staticmethod
    def _handle_smtp_exception(exception) -> Dict[str, any]:
        return {
            'valid': False,
            'step': 'exception',
            'code': 500
        }

    async def _verify_smtp(self, email: str, mx_host: str) -> Dict[str, any]:
        """Perform full SMTP dialogue with detailed stages."""
        try:
            smtp = smtplib.SMTP(timeout=self.timeout)
            smtp.set_debuglevel(self.debug_level)

            # Connection
            connect_response = smtp.connect(mx_host.rstrip('.'), port=settings.SMTP_PORT)
            if connect_response[0] != 220:
                return self._error_response('connection_failed', connect_response)

            # HELO/EHLO
            helo_response = smtp.helo()
            if helo_response[0] != 250:
                return self._error_response('helo_failed', helo_response)

            # MAIL FROM
            mail_from_response = smtp.mail('verify@yourdomain.com')
            if mail_from_response[0] != 250:
                return self._error_response('mail_from_failed', mail_from_response)

            # RCPT TO
            rcpt_response = smtp.rcpt(email)

            smtp.quit()

            return {
                'valid': rcpt_response[0] == 250,
                'code': rcpt_response[0],
                'message': rcpt_response[1],
                'step': 'completed'
            }

        except Exception as e:
            return self._handle_smtp_exception(e)

    async def verify_email(self, email: dict) -> Dict[str, any] | bool:
        """Advanced SMTP verification with detailed response."""
        mx_records = email.get('mx_records', [])

        if not mx_records:
            return {
                **email,
                'valid': False
            }

        response = await self._verify_smtp(email['email'], mx_records[0])
        return {
            **email,
            **response
        }

    async def filter(self, email):
        _email = await self.verify_email(email)
        return await super().filter(_email)
