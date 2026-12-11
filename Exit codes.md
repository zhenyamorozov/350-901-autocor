* `0` - success
* `1` - general catch-all error
* `2` - misuse of shell builtins / CLI args; Terraform plan - changes present
* `126` - command cannot execute
* `127` - command not found
* `128+N` - terminated by fatal signal `N`
* `130` - script terminated by Ctrl+C (SIGINT)
* `137` - forcefully killed (SIGKILL)
* `143` - gracefully terminated (SIGTERM)

In Python:
``` python
sys.exit(0)
sys.exit(1)
```

In bash:
``` sh
exit 0
exit 1
```

Catch the exit code in shell - `$?`:
``` sh
terraform plan  -detailed-exitcode
EXIT_CODE=$?
echo "Command finished with exit code $EXIT_CODE"
```

In Ansible: all normal, but:
**ignore_errors** - will exit with code 0:
``` yaml
- name: Check device type
  cisco.ios.ios_command:
    commands:
      - show version
  ignore_errors: yes
```

**failed_when** - set custom failure condition:
``` yaml
- name: Check device type
  cisco.ios.ios_command:
    commands:
      - show version
  register: result
  failed_when: "'Cisco IOS' not in result.stdout[0]"
```