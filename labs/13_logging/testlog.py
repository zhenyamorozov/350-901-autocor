import re
import logging
# must explicitly import handlers that are not very common
import logging.handlers

logging.basicConfig(
    level=logging.INFO,
    # handlers=[
    #     logging.handlers.SysLogHandler(address=('my-syslog.local', 514)),
    #     logging.handlers.HTTPHandler(
    #         host='logs.company.local',
    #         url='/api/logs',
    #         method='POST'
    #     )
    # ]
)
logging.info('Automation started')


### Log sanitization to mask secrets

# Define custom filter class
class SecretFilter(logging.Filter):
    SECRET_PATTERNS = [
        re.compile(r'(password=)[\S]+', re.IGNORECASE),
        re.compile(r'(token=)[\S]+', re.IGNORECASE),
        re.compile(r'(secret=)[\S]+', re.IGNORECASE),
    ]
    # redefine filter() to check patters and substitute secrets
    # returns True for the log message to be displayed
    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        for pattern in self.SECRET_PATTERNS:
            msg = pattern.sub(r'\1=***', msg)
        record.msg = msg
        return True

logging.getLogger().addFilter(SecretFilter())

logging.info('Exposing the secret: password=topsecret but the token=&^myapisr2yhshdfg')