from enum import Enum


class ExecutionMode(str, Enum):
    SYNC = "sync"
    STREAM = "stream"
    ASYNC = "async"
