"""Constants for the Overseerr Requests integration."""

DOMAIN = "overseerr_requests"

# Configuration
CONF_URL = "url"
CONF_API_KEY = "api_key"
CONF_USER_ID = "user_id"

# API Endpoints
API_BASE = "/api/v1"
ENDPOINT_SEARCH = f"{API_BASE}/search"
ENDPOINT_REQUEST = f"{API_BASE}/request"
ENDPOINT_TV = f"{API_BASE}/tv"
ENDPOINT_MOVIE = f"{API_BASE}/movie"
ENDPOINT_USER = f"{API_BASE}/user"
ENDPOINT_STATUS = f"{API_BASE}/status"

# Service Names
SERVICE_SEARCH = "search"
SERVICE_REQUEST_MOVIE = "request_movie"
SERVICE_REQUEST_TV = "request_tv"

# Service Attributes
ATTR_QUERY = "query"
ATTR_RESULT_ID = "result_id"
ATTR_MEDIA_TYPE = "media_type"
ATTR_SEASONS = "seasons"
ATTR_USER_ID = "user_id"
ATTR_TITLE = "title"

# Media Types
MEDIA_TYPE_MOVIE = "movie"
MEDIA_TYPE_TV = "tv"

# Cache
CACHE_EXPIRY_SECONDS = 300  # 5 minutes

# Errors
ERROR_AUTH = "authentication_failed"
ERROR_CONNECTION = "connection_failed"
ERROR_UNKNOWN = "unknown_error"
ERROR_NOT_FOUND = "not_found"
ERROR_INVALID_REQUEST = "invalid_request"

# Defaults
DEFAULT_TIMEOUT = 10
DEFAULT_SCAN_INTERVAL = 300  # 5 minutes

# Request Status
STATUS_PENDING = "pending"
STATUS_APPROVED = "approved"
STATUS_DECLINED = "declined"
STATUS_AVAILABLE = "available"
STATUS_PROCESSING = "processing"
STATUS_FAILED = "failed"

# Events
EVENT_MEDIA_REQUESTED = "overseerr_media_requested"
EVENT_MEDIA_STATUS_CHANGED = "overseerr_media_status_changed"

# Webhook
WEBHOOK_ID = "overseerr_requests_webhook"

