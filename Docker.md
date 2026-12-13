Benefits of containers in network automation:
* Portability - move workloads between hosts
* Isolation - run multiple projects with conflicting dependencies on the same host
* Reproducibility - rebuilt the exact environment
* Speed - spin up a fresh environment in seconds

Benefits of containers for pipelines:
* Consistent testing
* Parallel execution
* Clean state
* Resource efficiency

# Containers for automation tools

pyATS:
``` sh
docker pull ciscotestautomation/pyats:latest
docker run -v $(pwd):/workspace -w /workspace \
  ciscotestautomation/pyats:latest pyats learn interface \
  --testbed-file testbed.yaml --output outputs/
```

Terraform:
``` sh
docker run --rm -v $(pwd):/workspace -w /workspace \
  hashicorp/terraform:1.14 plan
```
Create shell alias:
``` sh
alias tf='docker run --rm -v .:/workspace -w /workspace hashicorp/terraform:1.6'

tf init
tf plan
tf apply
```

Ansible container:
Ansible does not have an official Docker image. So, build a preconfigured ansible with a minimal Dockerfile:
``` dockerfile
FROM python:3.11-slim
RUN pip install --no-cache-dir ansible-core paramiko netmiko
RUN ansible-galaxy collection install cisco.ios cisco.nxos
WORKDIR /ansible
```
Then build and tag:
``` sh
docker build -t ansible:latest
```
Then use it:
``` sh
# check version
docker run --rm ansible:latest ansible --version
# run playbook
docker run --rm -v .:/ansible -w /ansible ansible:latest \
  ansible-playbook -i inventory.yaml playbook.yaml
# run ad-hoc commands
docker run --rm -v .:/ansible -w /ansible ansible:latest \
  ansible all -i inventory.yaml -m cisco.ios.ios_command \
  -a "commands='show version'"
```

Netshoot `nicolaka/netshoot` - package of network troubleshooting utilities:
``` sh
# Test DNS resolution
docker run --rm nicolaka/netshoot dig switch01.lab.local

# Verify connectivity to a device on port 22
docker run --rm nicolaka/netshoot nc -zv 192.168.1.10 22

# Capture traffic on existing container interface
docker run -it --rm --net container:my-automation-container \ 
  nicolaka/netshoot tcpdump -i eth0
  
# Test network performance between containers
docker run -it --rm --net my-network nicolaka/netshoot
  iperf -c target-host
```

# `docker run` command arguments:
* `--rm` - remove container after completion
* `-i` - interactive
* `-t` - TTY, allocates a pseudo-TTY terminal, tells Docker to simulate a real terminal screen
* `-v local_dir:container_dir` (volume mount) mount local directory into the container (read/write)
* `-w` - set working directory inside the container
* `--net container:<name|id>` -  attach to an existing container network stack as a side-car

# Dockerfile

Setup ad base:
* `FROM`- base image
* `WORKDIR` - sets working directory for subsequent `RUN`, `CMD`, `ENTRYPOINT`, `COPY`, `ADD`
* `USER` - switch the user that will run subsequent commands and the final container

Adding content and installing:
* `COPY` - copy from local to container
* `ADD` - similar to `COPY` but can also download files from URLs or extract `.tar.gz`
* `RUN` - execute a command **during the build process**

Execution:
* `CMD ["python", "main.py"]` - provides what runs in container by default (overridable by `docker run image <command>`)
* `ENTRYPOINT  ["python", "main.py"]` - harder to override, `docker run` arguments are appended, not replace
* `ENV` - set env vars
* `EXPOSE 80` - for documentation purpose only, shows what port the application inside the container is listening to.