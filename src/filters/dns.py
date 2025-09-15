from functools import lru_cache

import dns.resolver

from src.filters import BaseFilter


class DNSFilter(BaseFilter):
    has_error = False

    def get_mx_records(self, domain: str) -> list:
        """Fetch MX records for a domain."""
        try:
            mx_records = dns.resolver.resolve(domain, 'MX')
            return [str(mx.exchange) for mx in mx_records]
        except dns.resolver.NoAnswer:
            self.has_error = True
            return []
        except dns.resolver.NXDOMAIN:
            self.has_error = True
            return []

    def get_spf(self, domain: str) -> str:
        try:
            answers = dns.resolver.resolve(domain, "TXT")
            for rdata in answers:
                record = str(rdata.strings[0], "utf-8") if hasattr(rdata, "strings") else str(rdata)
                if record.startswith("v=spf1"):
                    return record
        except Exception as e:
            self.has_error = True
            return ""
        return ""

    def get_dmarc(self, domain: str) -> str:
        try:
            answers = dns.resolver.resolve(f"_dmarc.{domain}", "TXT")
            for rdata in answers:
                record = str(rdata.strings[0], "utf-8") if hasattr(rdata, "strings") else str(rdata)
                if record.startswith("v=DMARC1"):
                    return record
        except Exception as e:
            self.has_error = True
            return ""
        return ""

    def get_dkim(self, domain: str, selector="default") -> str:
        try:
            dkim_domain = f"{selector}._domainkey.{domain}"
            answers = dns.resolver.resolve(dkim_domain, "TXT")
            for rdata in answers:
                return b"".join(rdata.strings).decode("utf-8")
        except Exception as e:
            self.has_error = True
            return ""
        return ""

    @lru_cache(maxsize=10000)
    def check_mx_cached(self, domain: str) -> dict:
        """Cached MX record checker."""
        mx_records = self.get_mx_records(domain)
        spf = self.get_spf(domain)
        dmarc = self.get_dmarc(domain)
        dkim = self.get_dkim(domain)

        return {
            'mx_records': mx_records,
            "spf": spf,
            "dmarc": dmarc,
            "dkim": dkim
        }

    def validate_email_mx(self, detail: dict) -> dict:
        """Production-ready MX validation."""
        try:
            domain = detail['email'].split('@')[1]
            details = self.check_mx_cached(domain)

            return {
                **detail,
                **details,
                'valid': not self.has_error
            }
        except Exception as e:
            return {
                **detail,
                'valid': False
            }

    async def filter(self, detail: dict):
        _email = self.validate_email_mx(detail)
        return await super().filter(_email)
