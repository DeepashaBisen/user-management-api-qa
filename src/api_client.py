import requests
import yaml
import os
from src.utils.logger import get_logger

logger = get_logger("api_client")

def load_config(env="dev"):
    cfg_path = os.path.join(os.path.dirname(__file__), "..", "config", f"{env}.yaml")
    with open(cfg_path, "r") as f:
        return yaml.safe_load(f)

class APIClient:
    def __init__(self, env="dev"):
        cfg = load_config(env)
        self.base_url = cfg["base_url"].rstrip("/")
        self.session = requests.Session()

    def _url(self, path):
        return f"{self.base_url}{path}"

    def post(self, path, json=None, **kwargs):
        url = self._url(path)
        logger.info(f"POST {url} -> {json}")
        r = self.session.post(url, json=json, **kwargs)
        logger.info(f"RESPONSE {r.status_code} {r.text}")
        return r

    def get(self, path, params=None, **kwargs):
        url = self._url(path)
        logger.info(f"GET {url} -> {params}")
        r = self.session.get(url, params=params, **kwargs)
        logger.info(f"RESPONSE {r.status_code} {r.text}")
        return r

    def put(self, path, json=None, **kwargs):
        url = self._url(path)
        logger.info(f"PUT {url} -> {json}")
        r = self.session.put(url, json=json, **kwargs)
        logger.info(f"RESPONSE {r.status_code} {r.text}")
        return r

    def delete(self, path, **kwargs):
        url = self._url(path)
        logger.info(f"DELETE {url}")
        r = self.session.delete(url, **kwargs)
        logger.info(f"RESPONSE {r.status_code} {r.text}")
        return r
