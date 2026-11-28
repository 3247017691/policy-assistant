import asyncio
import sys

import uvicorn
from dotenv import load_dotenv




if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


load_dotenv()

from config import config_manager  # ConfigureManager
from common import *
from web import app  # FastAPI ApplyExamples

async def main():
    """The staggermainentrancefunction forstartup Web Services"""
    await start_web()


async def start_web():
    """Start FastAPI Web Services"""

    host = config_manager.get(SERVER_HOST)
    port = int(config_manager.get(SERVER_PORT))


    config = uvicorn.Config(
        app,            # FastAPI Apply
        host=host,      # BindHost
        port=port,      # TiePort
        log_level="info",  # LogLevel
        access_log=False,  # CloseAccessLog
    )


    server = uvicorn.Server(config)


    await server.serve()

if __name__ == "__main__":
    asyncio.run(main())
