# Kong Gateway: DB-less Quickstart

A small, hands-on example of [Kong Gateway](https://docs.konghq.com/gateway/latest/) as an API gateway in front of two FastAPI microservices. Kong runs in **DB-less mode**: all routing is defined in one declarative YAML file, and no database is needed.

```
client ──► Kong (:8000) ──┬── /users  ──► user-service  (FastAPI)
                          └── /orders ──► order-service (FastAPI)
```

## Project structure

```
.
├── 01-kong-gateway-walkthrough.ipynb   # Step-by-step guide: start, test, inspect, tear down
└── kong-example/
    ├── docker-compose.yml              # Kong + two backend services
    ├── kong.yml                        # Kong declarative config (services & routes)
    └── app/                            # One FastAPI image shared by both services
        ├── Dockerfile
        ├── main.py
        └── requirements.txt
```

## Prerequisites

- Docker with the Compose plugin (`docker compose`)
- `curl`
- Jupyter, only if you want to use the notebook (`pip install notebook`)

## Quick start

```bash
cd kong-example
docker compose up -d --build

curl http://localhost:8000/users
# {"service":"user-service","message":"Hello from user-service"}

curl http://localhost:8000/orders
# {"service":"order-service","message":"Hello from order-service"}

docker compose down
```

## Using the notebook

Start Jupyter from the **project root**, so the relative paths to `kong-example/` resolve:

```bash
jupyter notebook 01-kong-gateway-walkthrough.ipynb
```

Run the cells from top to bottom. The notebook:

1. Checks that Docker, Compose and curl are installed
2. Shows the project files and config
3. Builds and starts the stack, then waits until Kong is ready
4. Sends requests through the gateway, including an unmatched route that returns 404
5. Measures latency
6. Lists the configured services and routes through the Admin API
7. Shows Kong's access logs
8. Restarts Kong to load config changes
9. Tears everything down

## Ports

| Port   | Bound to        | Purpose                                         |
|--------|-----------------|-------------------------------------------------|
| `8000` | all interfaces  | Kong **proxy**, where clients send requests     |
| `8001` | `127.0.0.1`     | Kong **Admin API** (`/status`, `/services`, `/routes`) |

The backend services are not published to the host. They can only be reached through Kong.

## How routing works

`kong-example/kong.yml`:

```yaml
services:
  - name: user-service
    url: http://user-service:8000      # Docker Compose service name
    routes:
      - name: users-route
        paths: [/users]
        strip_path: true               # /users/foo is forwarded as /foo
```

To add a new route or service, edit `kong.yml` and restart Kong. In DB-less mode the file is only read at startup:

```bash
docker compose -f kong-example/docker-compose.yml restart kong
```

## Notes

- **`KONG_DNS_ORDER: LAST,A,CNAME`** is set on purpose. Kong's default order looks up SRV records first. Docker's embedded DNS forwards those queries to the external resolver, which takes about 4 s to fail. Kong caches the failure for only 1 s, so without this setting many requests take about 4 s.
- The Kong container is named `kong-gateway`, so view its logs with `docker logs kong-gateway`.
