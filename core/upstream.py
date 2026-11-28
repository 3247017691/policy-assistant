"""policyhub-insurance-app REST UpstreamAddressParsing (agent Onlyaddress onside togglepoint).

REST Harmonization oftools (nuclearsafetyruleengine,productqueries) policyhub-gateway-app Gatewayaccess

    agent → policyhub-gateway-app:7068/policyhub-insurance-app/** → (StripPrefix=1) → lb://policyhub-insurance-app

Theone on theside of thegateway. `Path=/policyhub-insurance-app/**` Routes areworking. `lb://policyhub-insurance-app` Completed Nacos ServiceIdentification and
Loadbalance andunifiedassumption ofauthority/(b)restrictedflowagent Nomoremicroservices areavailable.

Teachingcontrast application.yml Its... `insurance.app.gateway-url` Back to thestraightlineif youreempty.
 (`insurance.app.host` + `port`), Theinterfaces ofbothpaths arefullyconsistent.

NoteMCP Nuclearsafetytools (mcp.underwrite.url)Nogateway,stillstraight. microservice.
"""
from common import (INSURANCE_APP_GATEWAY_URL, INSURANCE_APP_HOST,
                    INSURANCE_APP_PORT, INSURANCE_APP_ROUTE_PREFIX)
from config import config_manager, logger


def insurance_app_rest_base() -> str:
    """policyhub-insurance-app REST BasePrioritize thegateway, back to thedirectconnection when thegateway is notconfigured."""
    gateway = (config_manager.get(INSURANCE_APP_GATEWAY_URL) or "").strip().rstrip("/")
    if gateway:
        prefix = (config_manager.get(INSURANCE_APP_ROUTE_PREFIX, "/policyhub-insurance-app") or "").strip("/")
        return f"{gateway}/{prefix}" if prefix else gateway

    host = config_manager.get(INSURANCE_APP_HOST, "192.168.12.129")
    port = int(config_manager.get(INSURANCE_APP_PORT, 7065))
    logger.warning("[Upstream] insurance.app.gateway-url Unconfigured, back to thestraightcompany policyhub-insurance-app "
                   f"{host}:{port} (Noloadbalance)")
    return f"http://{host}:{port}"


def insurance_app_rest_url(path: str) -> str:
    """Collapse policyhub-insurance-app REST Fulladdresspath Like /product/find-insurance-product."""
    return insurance_app_rest_base() + "/" + (path or "").lstrip("/")
