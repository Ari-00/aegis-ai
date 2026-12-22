"""Disposable Linux CI fixture. Requires pgserver 0.1.4 and psycopg."""
import os, secrets, socket, subprocess, sys, tempfile
from pathlib import Path
import pgserver

def test():
    binary=Path(pgserver.__file__).parent/'pginstall/bin'
    with tempfile.TemporaryDirectory() as tmp:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=str(sock.getsockname()[1])
        admin=secrets.token_hex(24)
        secret=secrets.token_hex(24)
        pw=Path(tmp)/'pw'
        pw.write_text(admin+'\n')
        env=dict(os.environ,PGDATA=tmp+'/db',PGHOST='127.0.0.1',PGPORT=port,
                 PGUSER='postgres',PGPASSWORD=admin,AEGIS_DB_PASSWORD=secret)
        def command(name,*args):
            subprocess.run([binary/name,*args],env=env,check=True)
        command('initdb','-U','postgres','-A','scram-sha-256','--pwfile',pw,'-E','UTF8','--no-locale')
        command('pg_ctl','-l',tmp+'/log','-o',f"-p {port} -h 127.0.0.1 -k ''",'start')
        try:
            command('createdb','aegis')
            command('psql','-X','-v','ON_ERROR_STOP=1','-d','aegis','-f','scripts/init.sql')
            uri=f'postgresql+psycopg://aegis:{secret}@127.0.0.1:{port}/aegis'
            app=dict(os.environ,PYTHONPATH='.',DATA_DIR=tmp+'/files',AEGIS_TEST_DATABASE_URL=uri,
                     AEGIS_DATABASE_URL=uri,AEGIS_WORKERS='external')
            subprocess.run([sys.executable,'scripts/verify_cluster.py'],env=app,check=True)
            subprocess.run([sys.executable,'-m','pytest','tests','-q','--tb=short'],env=app,check=True)
        finally:
            command('pg_ctl','stop','-m','immediate')

if __name__=='__main__':test()
