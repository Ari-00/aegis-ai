import os
os.environ.pop("AEGIS_DATABASE_URL",None)
os.environ.pop("AEGIS_WORKERS",None)
if os.environ.get("AEGIS_TEST_DATABASE_URL"):
    os.environ["AEGIS_DATABASE_URL"]=os.environ["AEGIS_TEST_DATABASE_URL"]
