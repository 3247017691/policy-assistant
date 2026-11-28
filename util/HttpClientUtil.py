import requests


class HttpClientUtil:

    """
    Ageneric formicro-services HTTP ClientToolClass,
    Support GET / POST Request and take token Head andfaileddowngradeprocessing.
    """

    @staticmethod
    def get(url, token, params=None, timeout=20, fallback=None):
        """Send GET Please,:param url: RequestAddress"""
        headers = {"Authorization": token}
        try:
            response = requests.get(url, params=params, headers=headers, timeout=timeout)
            response.raise_for_status()  # If not 200 Directly to theanomaly.
            response.encoding = "utf-8"
            return response.json()
        except Exception as e:
            from config import logger
            logger.error(f"[GET] Requestfailed: {url}, Error: {e}")
            if callable(fallback):
                return fallback()  # De-scaling
            raise  # If theres nodowngrading, wellkeepdropping theanomaly.

    @staticmethod
    def post(url, token, data=None, json=None, timeout=20, fallback=None):
        """Send POST Please,:param url: RequestAddress"""
        headers = {"Authorization": token}
        try:
            response = requests.post(url, data=data, json=json, headers=headers, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            from config import logger
            logger.error(f"[POST] Requestfailed: {url}, Error: {e}")
            if callable(fallback):
                return fallback()
            raise
