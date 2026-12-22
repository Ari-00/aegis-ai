import os
import tempfile

os.environ.pop("AEGIS_CLOUD", None)
tmp = tempfile.TemporaryDirectory()
os.environ["DATA_DIR"] = tmp.name

def pytest_sessionfinish(session, exitstatus):
    import sys
    main = sys.modules.get("backend.app.main")
    if main and hasattr(main, "engine"):
        main.engine.dispose()
    tmp.cleanup()

os.environ.pop("AEGIS_DATABASE_URL",None)
os.environ.pop("AEGIS_WORKERS",None)
if os.environ.get("AEGIS_TEST_DATABASE_URL"):
    os.environ["AEGIS_DATABASE_URL"]=os.environ["AEGIS_TEST_DATABASE_URL"]
