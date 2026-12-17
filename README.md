# Graftcode version

This fork replaces the REST calls between `main_service` and the two backend services `service_1` and `service_2` with [Graftcode](https://www.graftcode.com). The topology stays the same: `service_1` (port 8001), `service_2` (port 8002) and `main_service` (port 8000) each run in their own process, and `main_service` calls the two backends over the network. `service_1` and `service_2` are now hosted by Graftcode Gateway (`gg`) instead of the Flask development server. `main_service` calls them through graft packages that Graftcode generated from the Python code, instead of `requests` + HTTP. The HTTP API of `main_service` (`/`, `/get_service_1`, `/get_service_2`, `/post_service_1`, `/post_service_2`) is unchanged.

## What changed (commit `2ebd113`)

- `services/service_1/app/views.py`, `services/service_2/app/views.py` (producers): the Flask routes `GET /service_N/api_1` and `POST /service_N/api_2` are replaced in place by the classes `Service1` / `Service2` with public static methods `api_1()` and `api_2(key)`. They return the same message as before, now as a `Service1Response` / `Service2Response` dataclass with one field, `msg`. The Flask-SQLAlchemy setup in `app/__init__.py`, the models and the SQLite files in `persistent/` are kept.
- `services/service_1/run.py`, `services/service_2/run.py`: `python run.py` still starts the service, but now it runs `gg --modules ./app/views.py --runtime python --port 8001` (8002 for `service_2`).
- `services/service_1/pyproject.toml`, `services/service_2/pyproject.toml` (new, 4 lines each): the module name and version that Graftcode uses for the generated grafts (`service_1` / `service_2`, 1.0.0).
- `services/main_service/app/views.py` (caller): `requests.get('http://service-N:800N/service_N/api_1')` is replaced by `ServiceN.api_1()`, and `requests.post(..., json=data)` by `ServiceN.api_2(data["key"])`, using the generated grafts `graft-pypi-service_1` and `graft-pypi-service_2`. The handlers still return `{"msg": ...}`. The service addresses can be set with `SERVICE_1_URL` and `SERVICE_2_URL`; the defaults are `ws://service-1:8001/ws` and `ws://service-2:8002/ws` (the docker-compose service names, now as `gg` WebSocket addresses).
- Dependencies: `requests` is replaced by the two grafts in `services/main_service/requirements.txt`. `.graftcode/` (binaries that `gg` extracts at startup) is added to `.gitignore`.
- Tests: the `service_1` and `service_2` tests call the service methods directly instead of the Flask test client. The `main_service` test is unchanged.
- Not changed: the Dockerfiles, `docker-compose.yml`, `docker-compose.test.yml`, `run.sh` and `test.sh`. The Docker setup was not converted or tested. The backend images would also need `gg`, and `main_service` would need the grafts installed.

Diff stats (`git diff --numstat 91dde85 2ebd113`):

| Part | Files | Added | Removed |
|---|---|---|---|
| Caller (`services/main_service/app/views.py`) | 1 | 22 | 9 |
| Producers (`services/service_1/app/views.py`, `services/service_2/app/views.py`) | 2 | 32 | 20 |
| Producer start scripts (`services/service_1/run.py`, `services/service_2/run.py`) | 2 | 10 | 4 |
| Producer module metadata (`pyproject.toml` x2) | 2 | 8 | 0 |
| Caller dependencies (`services/main_service/requirements.txt`) | 1 | 2 | 1 |
| Tests (`services/service_1/tests/test_example.py`, `services/service_2/tests/test_example.py`) | 2 | 16 | 12 |
| `.gitignore` | 1 | 3 | 0 |
| **Total** (`git diff --shortstat 91dde85 2ebd113`: 11 files changed, 93 insertions, 46 deletions) | 11 | 93 | 46 |

## How to run locally

Requirements: Python 3.10 or newer, and `gg` ([install](https://github.com/grft-dev/graftcode); tested with Gateway 1.5.1).

```bash
git clone https://github.com/pladynski/flask-microservice-architecture-template.git
cd flask-microservice-architecture-template
python3.10 -m venv .venv && . .venv/bin/activate
pip install -r services/service_1/requirements.txt

# the grafts come from the Graftcode registry; use the index URL that gg prints when a backend starts
pip install --extra-index-url <index URL printed by gg> -r services/main_service/requirements.txt

# terminal 1 and 2: the backends, hosted by gg on ws://localhost:8001/ws and ws://localhost:8002/ws
cd services/service_1 && python run.py
cd services/service_2 && python run.py

# terminal 3: main_service on http://localhost:8000, calling both backends through the grafts
cd services/main_service && SERVICE_1_URL=ws://localhost:8001/ws SERVICE_2_URL=ws://localhost:8002/ws python run.py

curl http://localhost:8000/get_service_1    # {"msg":"Return data to requester"}
curl http://localhost:8000/post_service_2   # {"msg":"Post data with input: value"}
```

Without docker-compose, `service-1` and `service-2` do not resolve to localhost, which is why `SERVICE_1_URL` and `SERVICE_2_URL` are set above.

`gg` loads the backend module in its own Python runtime, which must find Flask and Flask-SQLAlchemy, because `app/__init__.py` still creates the Flask-SQLAlchemy database. Start the backends with the virtual environment's packages on `PYTHONPATH` (`PYTHONPATH=<repo>/.venv/lib/python3.10/site-packages`). `gg` also needs the shared `libpython` of the interpreter. On the test machine Python 3.10 came from `uv`, so `HYPERTUBE_PYTHON_RUNTIME_PATH=<python>/lib/libpython3.10.so` and `PYTHONHOME=<python>` were set. `main_service` prints the configuration sources that the grafts check (`[GraftConfig] ...`) on the first call.

## Smoke test (2026-12-17)

The test ran from a fresh clone of this repository with Python 3.10.22 and Gateway 1.5.1, and compared the results with the upstream REST version (commit `91dde85`, Flask 2.0.3 on the same Python; `service-1` and `service-2` were mapped to 127.0.0.1 in `/etc/hosts`). Each service ran as its own process: `gg` for `service_1` (port 8001), `gg` for `service_2` (port 8002) and Flask for `main_service` (port 8000).

- Processes in the Graftcode run: `gg` service_1 PID 506475, `gg` service_2 PID 506476, `main_service` PID 506691. The established TCP connections to ports 8001 and 8002 belonged to `main_service` (PID 506691) on the client side.
- `GET /`, `GET /get_service_1`, `GET /get_service_2`, `GET /post_service_1` and `GET /post_service_2`, plus 10 rounds of the four service routes, returned the same status codes and bodies as the REST version, for example `/get_service_1` -> `200 {"msg": "Return data to requester"}` and `/post_service_2` -> `200 {"msg": "Post data with input: value"}`.
- `pytest`: `service_1` 2 passed, `service_2` 2 passed, `main_service` 1 passed, in both versions.
- When `service_1` was stopped, `/get_service_1` and `/post_service_1` returned `500` in both versions (REST: `requests.exceptions.ConnectionError`; Graftcode: `websockets.exceptions.WebSocketException`, connection to `ws://localhost:8001/ws` refused), while `/get_service_2` still returned `200`. After `service_1` was restarted (`gg` PID 507032), both routes returned `200` again, and `main_service` kept the same PID 506691.

Links: [graftcode.com](https://www.graftcode.com), [REST vs. Graftcode](https://www.graftcode.com/compare/rest), [quick start: expose a backend (Python)](https://github.com/grft-dev/graftcode-quick-start-guide/blob/main/2-expose-backend/python.md), [connect microservices (Python)](https://github.com/grft-dev/graftcode-quick-start-guide/blob/main/3-connect-microservices/python.md). Graftcode is free to use; only the Enterprise plan is paid.

---

# Flask-Microservice-Template

## Usage

To use this application, you will need to have Docker and Docker Compose installed on your system. Once you have those installed, navigate to the `Application` directory and run the `run.sh` script. This will start all the services defined in the `docker-compose.yml` file.

Here are the step-by-step instructions for using this microservice architecture:

1. Make sure you have Docker and Docker Compose installed on your system. If you don't have them installed, you can download them from their [website](https://www.docker.com/).

2. Open a terminal or command prompt and navigate to the `flask-microservice-template` directory.

3. Run the `run.sh` script by typing `sh run.sh` and pressing enter. This will start all the services defined in the `docker-compose.yml` file.

4. Open a web browser and navigate to `http://localhost:8000`. This will take you to the main page of the application.

## Architecture

This architecture consists of several microservices: `service_1`, `service_2`, and `main_service`. Each of these microservices has its own **Dockerfile**, which is used to build a Docker image for that service. The services also have their own directories named `app` that contain the Python files `__init__.py`, `views.py` and `models.py`. Additionally, each service has a `requirements.txt` file that specifies its dependencies and a `run.py` file that starts the service.

The different services are orchestrated together using a `docker-compose.yml` file in the Application directory.

## Testing
You can test each service by entering `pytest` in their each enviroment. To test the main application you need to run `test.sh` script in the `root` directory.

## Accessing External API Calls
You can access each API by specifying docker container name, port number and endpoint. 
For example:
* Container name: service_1
* Container port: 8001
* Endpoint: /service_1/api_1
* URL: http://service-1:8001/service_1/api_1

## Persistant Folder
Each service has a persistent folder where data is stored and remains even when Docker is restarted. This means that any changes made within Docker are also reflected on the local machine.
