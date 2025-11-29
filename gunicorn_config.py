# Gunicorn Configuration for Production
import multiprocessing
import os

# Server Socket
bind = "127.0.0.1:5000"
backlog = 2048

# Worker Processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# Logging
accesslog = "/var/log/wedbanhang/access.log"
errorlog = "/var/log/wedbanhang/error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Process Naming
proc_name = "wedbanhang"

# Server Mechanics
daemon = False
pidfile = "/var/run/wedbanhang.pid"
user = None
group = None
tmp_upload_dir = None

# SSL (if terminating SSL at Gunicorn level)
# keyfile = "/path/to/keyfile"
# certfile = "/path/to/certfile"

# Security
limit_request_line = 4096
limit_request_fields = 100
limit_request_field_size = 8190
