import os
from app import app
from graft_pypi_service_1 import GraftConfig as Service1Config
from graft_pypi_service_1.views.views import Service1
from graft_pypi_service_2 import GraftConfig as Service2Config
from graft_pypi_service_2.views.views import Service2

# same service addresses as before (docker-compose names), now the gg WebSocket endpoints
SERVICE_1_URL = os.environ.get('SERVICE_1_URL', 'ws://service-1:8001/ws')
SERVICE_2_URL = os.environ.get('SERVICE_2_URL', 'ws://service-2:8002/ws')

Service1Config.host = SERVICE_1_URL
Service1Config.stateless = True
Service2Config.host = SERVICE_2_URL
Service2Config.stateless = True

@app.route('/')
def index():
    return "Micro services with Docker and Flask <br> By: Biebras and YuelinXin <br> 2023-04-21"

@app.route('/get_service_1')
def get_service_1():
    response = Service1.api_1()
    return {"msg": response.msg}

@app.route('/get_service_2')
def get_service_2():
    response = Service2.api_1()
    return {"msg": response.msg}

@app.route('/post_service_1')
def post_service_1():
    data = {"key": "value"}
    response = Service1.api_2(data["key"])
    return {"msg": response.msg}

@app.route('/post_service_2')
def post_service_2():
    data = {"key": "value"}
    response = Service2.api_2(data["key"])
    return {"msg": response.msg}
