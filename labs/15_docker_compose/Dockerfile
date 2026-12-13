FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-client \
    sshpass \
    libssh-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    ansible-core \
    ansible-pylibssh

RUN ansible-galaxy collection install cisco.ios

COPY playbooks/ansible.cfg /etc/ansible/ansible.cfg

WORKDIR /project