from dataclasses import dataclass
from app import app, db
from app.models import Service1Model


@dataclass
class Service1Response:
    msg: str = ""


# service_1, hosted by the Graftcode Gateway (gg) instead of Flask routes
class Service1:
    @staticmethod
    def api_1() -> Service1Response:
        # get data from database
        return Service1Response(msg="Return data to requester")

    @staticmethod
    def api_2(key: str = "") -> Service1Response:
        return Service1Response(msg=f"Post data with input: {key}")
