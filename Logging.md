# Logging in Python

Production automation needs structured logging: timestamps, severity levels, output to persistent files. Plus proper exit codes for CI/CD pipelines.

``` python
import logging

log = logging.getLogger('config-tool')
log.info('Starting configuration process')
```

Severity levels:
* DEBUG
* INFO
* WARNING
* ERROR
* CRITICAL

Configure logging module:
``` python
import logging

logging.basicConfig(
	level=logging.INFO,
	# timestamp, deverity level, message
	format=`%(asctime)s [%(levelname)s] %(message)s`,
	# logs are sent to both file and console
	handlers=[
		logging.FileHandler('automation.log')
		logging.StreamHandler()
	]
)
```

Default configuration:  WARNING level or higher, sent to console.

# Logging in Ansible

Verbosity:
``` sh
ansible-playbook configure_routers.yaml -vvv
```

Persist Ansible logs:
* Env var: 
  ```
  export ANSIBLE_LOG_PATH=/tmp/ansible.log
  ```
* `ansible.cfg`:
  ``` ini
  [defaults]
  log_path = /var/log/ansible/automation.log
  ```

# Log storage

Platforms capture and store stdout by default:
* Docker - `docker logs <container`
* Kubernetes - `cubectl logs`
* systemd - `journalctl -u <service>`
* GitLab CI, GitHub Actions, Jenkins - capture logs automatically
* Cron - redirect with `>> /var/log/script.log 2>&1` (points stderr to where stdout is)
* Cloud providers: automatically capture (AWS CloudWatch)

To files with Python: add handler `logging.FileHandler('automation log')` to `logging.basicConfig()`

Logging to Syslog or HTTP server with Python:
``` python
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
```

