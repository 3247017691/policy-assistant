"""Nacos ConfigureManager (nacos-sdk-python 3.x). (We have touse thewalkfactory. create_config_service()/create_naming_...)

⚠️ Eventcycleconstraints (coredesignpoints for thiscategory)): 
nacos-sdk-python 3.x And thebottom is... grpc.aio, client (channel)Thecycle ofevents inwhich it wascreated
Tie it andthen call it fromanotherloop andthrow itaway. "got Future ... attached to a different loop".
The caller of thisitem isdistributed inmultiplecycles (FastAPI Maincycle / ResidencyBackstageCycle / Test ScriptCycle), 
So allclientoperations arepassed. _dispatch() SendUniquely toPermanentBackstageCycle (util.LoopRunner)
Implementation -Callers can becalled in anycyclewithoutconcern.
"""
import asyncio

from v2.nacos import (ClientConfigBuilder, NacosConfigService, NacosNamingService,
                      ConfigParam, RegisterInstanceParam, DeregisterInstanceParam)

from common import *  # Configure key Constant
from config import config_manager
from util.LoopRunner import LoopRunner


class NacosConfig:
    """Nacos Configure + RegisterManager (3.x - Awalk. API, Loop isirrelevant.)."""

    def __init__(self):

        self.__server_addr = config_manager.get(NACOS_SERVER_ADDR)                    # Nacos Address
        self.__username = config_manager.get(NACOS_USERNAME, "nacos")                 # Nacos Username
        self.__password = config_manager.get(NACOS_PASSWORD, "nacos")                 # Nacos Password
        self.__config_namespace = config_manager.get(NACOS_CONFIG_NAMESPACE, "public")  # ConfigureNamingSpace
        self.__config_group = config_manager.get(NACOS_CONFIG_GROUP, "SEATA_GROUP")   # ConfigureGroup
        self.__discovery_namespace = config_manager.get(NACOS_DISCOVERY_NAMESPACE, "public")  # RegisterNamespace
        self.__discovery_group = config_manager.get("nacos.discovery.group", "SEATA_GROUP")  # RegisterGroup
        self.__discovery_ip = config_manager.get(NACOS_DISCOVERY_IP, "127.0.0.1")      # This is themachine. IP
        self.__discovery_name = config_manager.get(NACOS_DISCOVERY_NAME, "default_server_name")  # Name ofservice

        self.__client_config = (ClientConfigBuilder()
                                .server_address(self.__server_addr)   # "host:port" Format, not with http://
                                .namespace_id(self.__discovery_namespace)
                                .username(self.__username)
                                .password(self.__password)
                                .log_dir("logs/")
                                .heart_beat_interval(5000)            # Heartbeatinterval (ms))
                                .build())


        self.__config_client = None
        self.__discovery_client = None

        self.__runner_lock: asyncio.Lock = None


    async def _dispatch(self, coro):
        """Sendclientoperationsfixed-range to thepermanent backstageloop forexecution.

        - Call thesquare andcircle backstage. → Direct await (Zero-turn, noloss of thermalpath.)
        - Caller inotherloops (FastAPI Maincycle/TestCycle)→ Send toBackstageCycle +
          wrap_future Wait.Backstageloops arededicated,permanent,serviceable andunlocked in anydirection.
        """
        return await LoopRunner.instance().run_async(coro)

    async def _start_on_runner(self):
        """Create aclient on apermanent back-officecycle (singleetc.onlyallowthrough _dispatch Call)."""
        if self.__runner_lock is None:
            self.__runner_lock = asyncio.Lock()
        async with self.__runner_lock:
            if self.__config_client is None:
                self.__config_client = await NacosConfigService.create_config_service(self.__client_config)
            if self.__discovery_client is None:
                self.__discovery_client = await NacosNamingService.create_naming_service(self.__client_config)

    async def start(self):
        """StepInitializationCreate andstart theconfigurationcentre/RegisteredCentreClient (Air Loopable))."""
        await self._dispatch(self._start_on_runner())

    async def stop(self):
        """CloseClient (FastAPI shutdown middle call anyloop can be modifiable)."""
        async def _do():
            for client in (self.__config_client, self.__discovery_client):
                if client is not None:
                    try:
                        await client.shutdown()
                    except Exception:
                        pass
            self.__config_client = None
            self.__discovery_client = None

        await self._dispatch(_do())

    async def load_config(self, data_id: str, group: str = None) -> str:
        """From Nacos Readspecifiedconfiguration (group Default to takeconfigurationgroup)."""
        async def _do():
            if self.__config_client is None:
                await self._start_on_runner()
            return await self.__config_client.get_config(
                ConfigParam(data_id=data_id, group=group or self.__config_group))

        return await self._dispatch(_do())

    async def add_config_listener(self, data_id: str, group: str, listener):
        """Registerconfigurationchangeslistening (renewedafterconfigurationchanges)."""
        async def _do():
            if self.__config_client is None:
                await self._start_on_runner()
            await self.__config_client.add_listener(data_id, group or self.__config_group, listener)

        await self._dispatch(_do())

    async def register_instance(self, ip: str, port: int,
                                service_name: str = None, group: str = None) -> bool:
        """Examples ofregisteredservices (ephemeral Im notsureif Im going to beable to do this.SDK Auto-maintenance of theheartbeat)."""
        async def _do():
            if self.__discovery_client is None:
                await self._start_on_runner()
            param = RegisterInstanceParam(
                ip=ip,
                port=port,
                service_name=service_name or self.__discovery_name,
                group_name=group or self.__discovery_group,
                ephemeral=True,
            )
            return await self.__discovery_client.register_instance(param)

        return await self._dispatch(_do())

    async def deregister_instance(self, ip: str, port: int,
                                  service_name: str = None, group: str = None) -> bool:
        """Examples ofwrite-offservices."""
        async def _do():
            if self.__discovery_client is None:
                await self._start_on_runner()
            param = DeregisterInstanceParam(
                ip=ip,
                port=port,
                service_name=service_name or self.__discovery_name,
                group_name=group or self.__discovery_group,
            )
            return await self.__discovery_client.deregister_instance(param)

        return await self._dispatch(_do())

    def get_config_client(self):
        """Access Nacos ConfigureCentreClientExamples"""
        return self.__config_client

    def get_discovery_client(self):
        """Access Nacos Registeredcentreclientexample"""
        return self.__discovery_client

    def get_discovery_ip(self):
        """Access tolocalservices IP"""
        return self.__discovery_ip

    def get_discovery_name(self):
        """Get yourownservicename"""
        return self.__discovery_name

    def get_discovery_group(self):
        """Group forAccess toRegisteredServices"""
        return self.__discovery_group



nacos_config = NacosConfig()
