"""
Snowflake. ID Generator (Twitter Snowflake Algorithms,zerodependency.).

Structure (64bit): 1bit Symbolbit(0) + 41bit millisecond timestamp + 5bit Datacentre
+ 5bit Machine + 12bit Serialnumber
"""
import hashlib
import socket
import threading
import time


DEFAULT_EPOCH = 1288834974657



def get_worker_id() -> int:
    """According to themachine, IP Generateone worker_id (0~31 (Range) Snowflake ID Generator."""
    hostname = socket.gethostname()  # Hostname of themachine
    ip = socket.gethostbyname(hostname)  # Hostnamecorresponding to thehostname IP Address
    hash_val = int(hashlib.md5(ip.encode()).hexdigest(), 16)  # MD5 Hash androunded it up.
    return hash_val % 32  # Snowflake worker_id Limit to 0~31


class SnowflakeGenerator:
    """Twitter Snowflake Algorithms areachieved (lineworksecure,clock-backedprotection))."""

    def __init__(self, worker_id: int, datacenter_id: int = 0, epoch: int = DEFAULT_EPOCH):
        if not (0 <= worker_id <= 31):
            raise ValueError(f"worker_id Itmust be. 0~31 Between, for the timebeing{worker_id}")
        if not (0 <= datacenter_id <= 31):
            raise ValueError(f"datacenter_id Itmust be. 0~31 Between, for the timebeing{datacenter_id}")
        self.worker_id = worker_id
        self.datacenter_id = datacenter_id
        self.epoch = epoch
        self.sequence = 0          # 12bit Serialnumber
        self.last_timestamp = -1   # LastGenerated ID msec timestamp
        self._lock = threading.Lock()

    def _wait_next_ms(self, last_timestamp: int) -> int:
        """Scrollinguntil thenextmillisecond (processing when theserialnumber isexhausted))."""
        ts = int(time.time() * 1000)
        while ts <= last_timestamp:
            ts = int(time.time() * 1000)
        return ts

    def __next__(self) -> int:
        with self._lock:
            ts = int(time.time() * 1000)
            if ts == self.last_timestamp:

                self.sequence = (self.sequence + 1) & 0xFFF
                if self.sequence == 0:
                    ts = self._wait_next_ms(self.last_timestamp)
            else:

                self.sequence = 0
            if ts < self.last_timestamp:
                raise RuntimeError(f"Clockechodetected ({self.last_timestamp} -> {ts}), DenyGenerating ID")
            self.last_timestamp = ts
            return ((ts - self.epoch) << 22) \
                | (self.datacenter_id << 17) \
                | (self.worker_id << 12) \
                | self.sequence




generator = SnowflakeGenerator(get_worker_id())



def get_id() -> int:
    """
    Get thenextglobalonly ID.
    Returnone callper call 64 Bit integer,guaranteedglobalunique.
    """
    return next(generator)



if __name__ == '__main__':
    ids = [get_id() for _ in range(10)]
    print(ids)
    print("Unique", len(set(ids)) == 10)
