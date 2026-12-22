"""Launch an isolated local PostgreSQL profile with two consumers."""
import os, secrets, subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
env=Path("private/cluster.env")
env.parent.mkdir(exist_ok=True)
if not env.exists():
    with os.fdopen(os.open(env,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"w") as f:
        for key in ("AEGIS_DB_ADMIN","AEGIS_DB_PASSWORD"):
            print(key+"="+secrets.token_hex(32),file=f)
opts=["docker","compose","--env-file",str(env),"-f","compose.postgres.yaml"]
subprocess.run(opts+["config","--quiet"],check=True)
subprocess.run(opts+["up","--build","--scale","worker=2"],check=True)
