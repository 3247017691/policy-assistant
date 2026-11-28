from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session, declarative_base
from config import config_manager
from common import *


database_url = config_manager.get(DB_URL)



engine = create_engine(
    url=database_url,
    pool_size=config_manager.get(DB_POOL_SIZE),       # Size ofconnectpool (minimumnumber ofconnections to bemaintainedsimultaneously))
    max_overflow=config_manager.get(DB_MAX_OVERFLOW), # Maximumnumber oftemporaryconnectionsbeyond thehoursallowed forpool
    pool_timeout=config_manager.get(DB_POOL_TIMEOUT), # Maximumwaiting time when noconnection isavailable in thepool (sec))
    pool_recycle=config_manager.get(DB_POOL_RECYCLE), # Connectionrecovery time (sec),avoidexpiration ofconnection
    pool_pre_ping=True,                               # Thebloggersays that thegovernment is nottaking anyaction.PG Autoreconnectafterrestart
    echo=bool(config_manager.get(DB_ECHO))            # Whether tooutput onconsole SQL Logging
)



Base = declarative_base()


SessionLocal = scoped_session(sessionmaker(bind=engine))
