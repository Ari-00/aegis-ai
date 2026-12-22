"""One PostgreSQL queue consumer per process. Stop gracefully between jobs."""
import signal
import time
from threading import Event
from .app import jobs, main as m

stop=Event()

def take():
    with m.engine.connect().execution_options(isolation_level="AUTOCOMMIT") as lock:
        keys=list(m.run(lock,"select id from jobs where payload is not null order by created limit 64").scalars())
        for key in keys:
            if stop.is_set(): break
            if not m.run(lock,"select pg_try_advisory_lock(hashtextextended(?, 743))",key).scalar():
                continue
            try:
                jobs.process(key)
            finally:
                m.run(lock,"select pg_advisory_unlock(hashtextextended(?, 743))",key)
            return True
    return False

if __name__=="__main__":
    if not jobs.external():
        raise SystemExit("Set AEGIS_WORKERS=external and AEGIS_DATABASE_URL for PostgreSQL.")
    for sig in (signal.SIGINT,signal.SIGTERM):
        signal.signal(sig,lambda *_:stop.set())
    while not stop.is_set():
        if not take():stop.wait(.5)
