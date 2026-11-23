GUI web-based tool
Browse models
Interact with devices
Test and validate YANG payloads
Helps to migrate to YANG
Makes RESTCONF practical

Installs as a Docker container via docker-compose

* Connect to a device
* YANG Suite discovers models used by the device (`/restconf/data/ietf-yang-library:modules-state`) and downloads the .yang files from the device itself
* Generate API OpenAPI specs and provide Swagger UI
* Browse endpoints and request/response structure, make actual requests, testing
* Export to Python