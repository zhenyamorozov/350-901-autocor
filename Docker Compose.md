Defines multiple containers, their configurations, and their relationships.

`docker-compose.yaml`:
``` yaml
services:
  netbox-db:
    image: postgres:15
    environment:
      POSTGRES_PASSWORD: secret
  netbox:
    image: netboxcommunity/netbox
    ports:
      - "8080:8080"
    depends_on:
      - netbox_db
  ansible:
    image: ansible:latest
    volumes:
      - .:/ansible
    command: tail -f /dev/null
```

Docker Compose automatically creates an isolated network for services defined in the same file. Containers can reach each other by service name: `http://netbox:8080`

Building and starting:
``` sh
# Build the images 
docker compose build

# Start all services in detached mode
docker compose up -d

# Start and force-(re)build images
docker compose up -d --build

# Start sepcific services only
docker compose up -d netbox automation

# Start a non-conventional compose file
docker compose -f docker-compose.prod.yaml up -d
```

Stopping:
``` sh
# Stop all services but keep containers
docker compose stop

# Stop and remove containers, networks
docker compose down

# Stop, remove containers and delete volumes (removes data)
docker compose down -v
```

Viewing status and logs:
``` sh
# List running services
docker compose ps

# View logs from all services
docker compose logs

# Follow logs from a specific service
docker compose logs -f automation

# View last 50 lines of logs
docker compose logs --tail 50
```

Executing commands:
``` sh
# Open a shell in a container
docker compose exec automation bash

# Run a single command
docker compose exec automation ansible-playbook site.yml

# Attach to the primary container session, if it was open with `-it`
# Ctrl+C breaks container, use Ctrl+P,Q to safely detach
docker compose attach automation

# Run a one-off command in a new conatiner
docker compose run --rm <service-name> <command>
```

`docker-compose` is legacy, used to be a standalone Python script.

* `-d`, `--detach` - run containers in background

# Compose file

Top level:
`services` - always required. Defines containers.
`name` - sets the project name
`networks` - to define custom networks for containers to communicate
`volumes` - declare named volumes
`configs` - declare non-secret config blobs
`secrets` - for sensitive values
`profiles` - start only subsets of services based on profiles

``` yaml
name: myapp
services:
  web:
    image: nginx:alpine
    networks: [front]
    configs:
      - source: app_cfg
        target: /etc/app/config.yml
	secrets:
	  - db_password
	profiles:
	  - dev
  worker:
    image: busybox
    command: ["sh", "-c", "echo running"]
    profiles: ["ci"]
  db:
    image: postgres:16
    volumes:
      - dbdata:/var/lib/postgresql/data
    networks: [front]
networks:
  front:            # blank, defaults applied
  back: {}          # explicit empty object, same effect as blank
  dmz:              # with config
    external: true
    name: dmz_net
volumes:
  data:
configs:
  app_cfg:
    file: ./config.yml
secrets:
  db_password:
    file: ./secrets/db_password.txt
```

Service configuration:
* `image: netboxcommunity/netbox:latest`
* `container-name: netbox-app` - assign a specific name to the container, use sparingly as it prevents running multiple instances of the same Compose file
* `ports: ["8080:8080"]` - map ports **host:container**
* ``` yaml
  environment:
    SUPERUSER_NAME=admin
    SUPERUSER_PASSWORD=admin
  ```
  set env vars inside the container
* ``` yaml
  volumes:
    - ./config:/etc/netbox/config            # host path binds mount
    - netbox-media:/opt/netbox/netbox/media  # named volume uses Docker storage
  ```
  mount volumes **host:container**
* `depends_on: ["netbox_db"]` - controls start order
* `restart: unless-stopped` - defines restart behavior.

Build service from Dockerfile instead of a pre-built image:
``` yaml
build:
  context: .                         # directory contaning Dockerfile
  dockerfile: Dockerfile.automation  
  args:                              # build-time env vars
	PYTHON_VERSION: "3.11"
image: my-automation:latest          # tag the built image for reuse
```

Restart policies:
* `no` - never restart (default), use for one-off tasks or debugging
* `always` - always restart, including after Docker daemon restarts, us for production services
* `on-failure` - restart only if container exits with non-zero code. Optionally limit retries: `on-failure: 5`
* `unless-stopped` survives daemon restarts but respects manual stops.

Resource limits:
``` yaml
deploy:
  resources:
	limits:
	  cpus: "2.0"
	  memory: 2G
	reservations:
	  cpus: "0.5"
	  memory: 512M
```
* **limits** - maximum resources for container
* **reservations** - minimum resources Docker guarantees for the container.

Interactive containers:
``` yaml
stdin_open: true          # equivalent to docker run -i
tty: true                 # equivalent to docker run -t
working_dir: /automation
```

Commands and entrypoints:
``` yaml
command: ["python", "/scripts/validate_network.py"]  # override default command

command: tail -f /dev/null  # keep container running for interactive use

# override both entrypoint and command
entrypoint: ["/bin/sh", "-c"]
command: ["echo 'Custom startup' && /opt/netbox/launch.sh"]
```

Logging configuration:
``` yaml
logging:
  driver: json-file  # stores logs locally; also `syslog` and `none`
  max-size: "10m"    # max log size before rotatiom
  max-file: "3"      # number of rotated files to retain
```

Labels:
``` yaml
labels:
  - "app.team=network-automation"
  - "app.environment=development"
  - "app.version=3.7.0"
```

Filter by label: `docker ps --filter "label=app.team=network-automation"`

Combine multiple Compose files:
``` sh
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```
Docker reads files in the order they are listed.

Healthchecks and 
``` yaml
netbox-db:
  healthcheck:
    test: ["CML-SHELL", "pg_isready -U netbox"]
    interval: 10s
    timeout: 5s
    retries: 5
netbox:
  depends_on:
    netbox-db:
      condition: service-healthy  # wait until healthcheck passes
```

Networks:
* External networks - Docker does not create a new network, but connects container to the existing one.
  Bind internal network `lab-network` to the existing `clab-topology-mgmt`:
  ``` yaml
  networks:
    lab-network:
      external: true
      name: clab-topology-mgmt
  ```
* Custom subnets:
  ``` yaml
  networks:
    automation-net:
	  driver: bridge  # bridge creates a private internal network on the host
	  ipam:           # signals the custom IP configuration
	    config:
	      - subnet: 172.28.0.0/16
  ```

Bind mounts and Named volumes.
* Bind mounts - for code and configuration that actively changes during development
* Named volumes - for data that must persist (databases, collected snapshots,..)
``` yaml
services:
  automation:
    image: ansible:latest
    volumes:
      # Bind mounts
      - ./playbooks:/automation/playbooks
      - ./inventory:/automation/inventory:ro  # with read-only protection
  netbox-db:
    image: postgres:15-alpine
    volumes:
      # Reference a named volume
      - db-data:/var/lib/postgresql/data
volumes:
  # Define a named volume
  db-data:
    driver: local
    driver-opts:
      type: none
      device: /data/postgres
      o: bind
  shared-data:
    external: true
    name: existing-volume
```

Env vars:
Docker Compose automatically reads the `.env` file.
Reference variables:
``` yaml
environment:
  POSTGRES_PASSWORD: ${DB_PASSWORD}
```

Secret values are mounted as files inside the container (more secure than `.env`):
``` yaml
secrets:
  db_password:
    file: ./secrets/db_password
```

Profiles - start subsets of services. Any service marked with a profile is ignored by default. For example, start with the `monitoring` profile:
``` yaml
services:
  netbox:
    # always starts
  automation:
    # always starts
  prometheus:
    profiles:
      - monitoring
  grafana:
    profiles:
      - monitoring          
```

Start with monitoring:
``` sh
docker compose --profile monitoring up  -d
```

Production-Ready Compose checklist:
* Services isolated by custom networks (front-end and back-end separated)
* Database and application data persisted in named volumes
* Credentials extracted to `.env`
* Dependencies managed with health checks
* Optional services grouped into profiles