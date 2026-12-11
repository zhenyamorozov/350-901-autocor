import logging
# must explicitly import handlers that are not very common
import logging.handlers

logging.basicConfig(
    level=logging.INFO,
    handlers=[
        logging.handlers.SysLogHandler(address=('my-syslog.local', 514)),
        logging.handlers.HTTPHandler(
            host='logs.company.local',
            url='/api/logs',
            method='POST'
        )
    ]
)
logging.info('Automation started')