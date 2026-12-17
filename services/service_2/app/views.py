from dataclasses import dataclass
from app import app, db
from app.models import Service2Model


@dataclass
class Service2Response:
    msg: str = ""


# service_2, hosted by the Graftcode Gateway (gg) instead of Flask routes
class Service2:
    @staticmethod
    def api_1() -> Service2Response:
        # get data from database
        return Service2Response(msg="Return data to requester")

    @staticmethod
    def api_2(key: str = "") -> Service2Response:
        return Service2Response(msg=f"Post data with input: {key}")
