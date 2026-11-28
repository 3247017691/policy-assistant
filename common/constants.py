"""GlobalConfiguration key Constant.AssumptionsAllconstants are application.yml Pointsub-routingstring (cooperating) config_manager.get(KEY) Use,avoiddispersingmagicstrings.)"""

SERVER_HOST = "server.host"
SERVER_PORT = "server.port"


DB_URL = "db.url"
DB_POOL_SIZE = "db.pool_size"
DB_MAX_OVERFLOW = "db.max_overflow"
DB_POOL_TIMEOUT = "db.pool_timeout"
DB_POOL_RECYCLE = "db.pool_recycle"
DB_ECHO = "db.echo"


AI_OPENAI_MODEL = "ai.openai.model"
AI_OPENAI_API_KEY = "ai.openai.api-key"
AI_OPENAI_BASE_URL = "ai.openai.base-url"
AI_OPENAI_TEMPERATURE = "ai.openai.temperature"
AI_OPENAI_TIMEOUT = "ai.openai.timeout"


A2A_RAG_URL = "a2a.rag.url"
A2A_RAG_TIMEOUT = "a2a.rag.timeout"
A2A_RAG_RETRY_INTERVAL = "a2a.rag.retry-interval"


AI_ADVISOR_MAX_MESSAGES = "ai.advisor.max-messages"
AI_ADVISOR_TTL_SECONDS = "ai.advisor.ttl-seconds"


HITL_ENABLED = "ai.hitl.enabled"
HITL_MAX_ROUNDS = "ai.hitl.max-rounds"


CHECKPOINT_ENABLED = "checkpoint.enabled"
CHECKPOINT_DSN = "checkpoint.dsn"            # Leaveemptyby db.url - Im not akid. +psycopg Prefix)
CHECKPOINT_POOL_SIZE = "checkpoint.pool-size"



INSURANCE_APP_GATEWAY_URL = "insurance.app.gateway-url"
INSURANCE_APP_ROUTE_PREFIX = "insurance.app.route-prefix"


INSURANCE_APP_HOST = "insurance.app.host"
INSURANCE_APP_PORT = "insurance.app.port"
INSURANCE_APP_TIMEOUT = "insurance.app.timeout"


INSURANCE_APP_PRODUCT_LIST_PATH = "insurance.app.product-list-path"
PRODUCT_RECOMMEND_LIMIT = "product.recommend.limit"




INSURANCE_APP_WARRANTY_LIST_PATH = "insurance.app.warranty-list-path"

INSURANCE_APP_WARRANTY_DETAIL_PATH = "insurance.app.warranty-detail-path"
INSURANCE_QUERY_LIMIT = "insurance.query.limit"


INSURANCE_APP_SICK_SEARCH_PATH = "insurance.app.sick-search-path"
INSURANCE_APP_UNDERWRITE_BATCH_PATH = "insurance.app.underwrite-batch-path"
INSURANCE_APP_UNDERWRITE_SCOPE_PATH = "insurance.app.underwrite-scope-path"

UNDERWRITE_TOOL_PROVIDER = "underwrite.tool.provider"   # http | mcp


MCP_UNDERWRITE_URL = "mcp.underwrite.url"

NACOS_SERVER_ADDR = "nacos.server-addr"
NACOS_USERNAME = "nacos.username"
NACOS_PASSWORD = "nacos.password"
NACOS_CONFIG_NAMESPACE = "nacos.config.namespace"
NACOS_CONFIG_GROUP = "nacos.config.group"
NACOS_DISCOVERY_NAMESPACE = "nacos.discovery.namespace"
NACOS_DISCOVERY_GROUP = "nacos.discovery.group"
NACOS_DISCOVERY_IP = "nacos.discovery.ip"
NACOS_DISCOVERY_NAME = "nacos.discovery.name"


REDIS_HOST = "redis.host"
REDIS_PORT = "redis.port"
REDIS_PASSWORD = "redis.password"
REDIS_DB = "redis.db"


AUTH_USER_TOKEN_HEADER = "auth.user-token.header"
AUTH_USER_TOKEN_KEY_PREFIX = "auth.user-token.key-prefix"
