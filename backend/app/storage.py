"""Local SQLite by default. PostgreSQL is explicitly selected per deployment."""
import json,os
from sqlalchemy import create_engine, event
from . import cloud

def connect(base):
    uri=os.getenv("AEGIS_DATABASE_URL")
    if not uri:
        return create_engine("sqlite:///"+str(base/"store.db"),connect_args={"timeout":60,"check_same_thread":False})
    if not uri.startswith("postgresql+psycopg://"):
        raise ValueError("Set AEGIS_DATABASE_URL to a postgresql+psycopg connection.")
    if cloud.enabled():
        engine = create_engine(uri, pool_pre_ping=True, hide_parameters=True,
            pool_size=4, max_overflow=2, pool_recycle=240,
            connect_args={"connect_timeout": 12, "sslmode": "require", "prepare_threshold": None})

        @event.listens_for(engine, "begin")
        def private_schema(conn):
            conn.exec_driver_sql("SET LOCAL search_path TO aegis, extensions")
        return engine
    return create_engine(uri,pool_pre_ping=True,hide_parameters=True,connect_args={"connect_timeout":8})

def postgres(c):
    return c.dialect.name=="postgresql"

def run(c,sql,*args):
    if postgres(c):
        sql=sql.replace("?","%s")
        if sql.startswith("insert or ignore"):
            sql=sql.replace("insert or ignore","insert")+" on conflict do nothing"
        if sql.startswith("insert or replace into assignments"):
            sql=sql.replace("insert or replace","insert")+" on conflict(w,finding) do update set u=excluded.u"
        sql=sql.replace("json_extract(detail,'$.score')","(detail::jsonb->>'score')::int")
        sql=sql.replace("json_extract(detail,'$.classification')","(detail::jsonb->>'classification')")
        sql=sql.replace("created,rowid","created,ctid").replace("created desc,rowid","created desc,ctid")
        if sql=="begin immediate":
            sql="select pg_advisory_xact_lock(27461915)"
    return c.exec_driver_sql(sql, args)

def initialize(c):
    # Serialize DDL when a worker and the API start together.
    run(c,"select pg_advisory_xact_lock(27461914)")
    if cloud.enabled():
        if c.exec_driver_sql("SELECT current_schema()").scalar() != "aegis":
            raise RuntimeError("Run scripts/supabase.sql before starting the cloud backend")
    else:
        run(c,"create extension if not exists vector")
    for table in (
        "users(id text primary key,email text unique,name text,password text)",
        "spaces(id text primary key,name text,demo int,impact int)",
        "members(w text,u text,role text,primary key(w,u))",
        "sessions(token text primary key,u text,w text,expires double precision)",
        "docs(id text primary key,w text,title text,kind text,filename text,version int,digest text,rows text,created double precision,encoder text,unique(w,digest))",
        "findings(id text primary key,w text,ref text,target text,detail text,status text,note text,override int,reviewer text,created double precision,unique(w,ref,target,id))",
        "events(w text,actor text,action text,created double precision,ms double precision)",
        "assignments(w text,finding text,u text,primary key(w,finding))",
        "approvals(w text,digest text,actor text,created double precision,primary key(w,digest))",
        "chats(id text primary key,w text,u text,result text,created double precision)",
        "decisions(w text,finding text,actor text,status text,note text,score int,created double precision)",
        "jobs(id text primary key,w text,u text,label text,state text,done int,total int,created double precision,detail text,payload bytea,kind text)",
        "passages(id text primary key,w text,doc text references docs(id) on delete cascade,embedding vector(384))",
        "schema_releases(version int primary key,installed_at timestamptz default now())",
    ):
        run(c,"create table if not exists "+table)
    for table,cols in [("docs","w,created"),("findings","w,created"),("events","w,created"),("passages","w,doc"),("chats","w,u,created"),("jobs","w,u,created")]:
        run(c,f"create index if not exists {table}_aegis_scope on {table}({cols})")
    run(c,"create index if not exists passages_cosine on passages using hnsw (embedding vector_cosine_ops)")
    run(c,"insert into schema_releases(version) values(1) on conflict do nothing")

def update_vectors(c, workspace, doc, rows):
    if not postgres(c):return
    run(c,"delete from passages where w=? and doc=?",workspace,doc)
    values=[(r["id"],workspace,doc,json.dumps(r["vector"],allow_nan=False)) for r in rows]
    if values:
        c.exec_driver_sql("insert into passages values(%s,%s,%s,%s::vector)",values)

def nearest(c,w,docs,query,k):
    params=(w,list(docs),json.dumps(query.tolist(),allow_nan=False),k)
    sql="select id from passages where w=? and doc=any(?::text[]) order by embedding <=> ?::vector limit ?"
    ids=[r[0] for r in run(c,sql,*params)]
    if len(ids)<k:
        # Older HNSW implementations can stop early after filtering.
        ids=[r[0] for r in run(c,sql.replace("embedding <=> ?::vector","(embedding <=> ?::vector) + 0"),*params)]
    return ids
