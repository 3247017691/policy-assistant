from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from starlette.responses import PlainTextResponse

from agent import AGENTS
from common import *  # Configure key Constant (SERVER_PORT Wait.)
from config import logger
from config.NacosConfig import nacos_config
from config.ConfigManager import config_manager

from web.routers import *



@asynccontextmanager
async def lifespan(_app: FastAPI):
    """FastAPI lifespan (Replaceold scaffolding add_event_handler--FastAPI 0.143 Removed API)"""
    await startup()
    yield
    await shutdown()



app = FastAPI(
    title="Insurancesmartbodysystem",
    description="Insurancesmartbodysystem",
    lifespan=lifespan,
)



def system_exception_handler(req: Request, exc: Exception):
    """
    Globalabnormalityprocessingfunction,converts theanomaly to 500 Response
    """
    return PlainTextResponse(
        content=str(exc),
        status_code=500
    )



app.add_exception_handler(Exception, system_exception_handler)


async def register_service_to_nacos():
    """
    Registeredservice to Nacos (nacos-sdk-python 3.x: - Awalk. API + SDK Auto-maintenance of theheartbeat).
    """
    try:
        ip = nacos_config.get_discovery_ip()
        port = int(config_manager.get(SERVER_PORT, 7090))
        service_name = nacos_config.get_discovery_name()
        group = nacos_config.get_discovery_group()

        ok = await nacos_config.register_instance(ip=ip, port=port)
        if ok:
            logger.info(f"Serviceregistered Nacos: {service_name} ({ip}:{port}, group={group})")
        else:
            logger.error(f"Registeredservices to Nacos Failedregister_instance Back {ok}")
    except Exception as e:
        logger.error(f"Registeredservices to Nacos Failed: {e}")


async def deregister_service_from_nacos():
    """
    From Nacos Examples ofwrite-offservices.
    """
    try:
        ip = nacos_config.get_discovery_ip()
        port = int(config_manager.get(SERVER_PORT, 7090))
        service_name = nacos_config.get_discovery_name()

        ok = await nacos_config.deregister_instance(ip=ip, port=port)
        if ok:
            logger.info(f"Service from Nacos Write-offs: {service_name} ({ip}:{port})")
        else:
            logger.error(f"From Nacos Write-offservicesfailedderegister_instance Back {ok}")
    except Exception as e:
        logger.error(f"From Nacos Failedwrite-offservices: {e}")


async def startup():
    """
    StartwebServiceexecution
    - InitializeAll Agent
    - Registeredservices to Nacos
    """
    await nacos_config.start()

    for agent in AGENTS.values():
        await agent.init()

    await register_service_to_nacos()

async def shutdown():
    """
    ClosewebServiceexecution
    - From Nacos Write-offservices
    - Destroy all of them. Agent
    """

    await deregister_service_from_nacos()

    await nacos_config.stop()


    for agent in AGENTS.values():
        await agent.destroy()




# /ai/advisor/ → chat_router + session_router
app.include_router(chat_router, prefix="/ai/advisor", tags=["AIInsuranceconsultant-Chat"])
app.include_router(session_router, prefix="/ai/advisor", tags=["AIInsuranceconsultant-Session"])
app.include_router(underwrite_router, prefix="/ai/underwrite", tags=["SmartNuclearSecurity"])
app.include_router(demo_router, prefix="/ai/demo", tags=["AIConnectivitytesting"])
app.include_router(health_router, tags=["System"])