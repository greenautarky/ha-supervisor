"""test json."""

from importlib.metadata import distributions
import re
import time
from typing import NamedTuple

from supervisor.utils import json as supervisor_json
from supervisor.utils.json import (
    json_dumps,
    json_loads,
    read_json_file,
    write_json_file,
)


def test_orjson_only_required_by_test_client() -> None:
    """Fail when a dependency of the Supervisor requires orjson.

    orjson has unpatched vulnerabilities, we use the meteorjson fork. Only
    aiohasupervisor (requirements_tests.txt, never in the image) may still pull
    it into the test environment. That the image itself has no orjson is
    asserted on the built image in build-ga-supervisor.yml.
    """
    requires_orjson = {
        dist.metadata["Name"].lower()
        for dist in distributions()
        for requirement in dist.requires or []
        if re.match(r"orjson(?![\w.-])", requirement, re.IGNORECASE)
        and "extra ==" not in requirement
    }
    assert requires_orjson <= {"aiohasupervisor"}
    assert supervisor_json.orjson.__name__ == "meteorjson"


def test_json_loads_key_cache_not_poisonable() -> None:
    """A parsed document must not change the keys of a later one."""
    json_loads(b'{"admin":false}')
    assert json_loads(b'{"group:tkim2bobgfja6gmln7n":true}') == {
        "group:tkim2bobgfja6gmln7n": True
    }


def test_file_permissions(tmp_path):
    """Test file permissions."""
    tempfile = tmp_path / "test.json"
    write_json_file(tempfile, {"test": "data"})
    assert tempfile.is_file()
    assert oct(tempfile.stat().st_mode)[-3:] == "600"


def test_new_file_permissions(tmp_path):
    """Test file permissions."""
    tempfile = tmp_path / "test.json"
    tempfile.write_text("test")
    assert oct(tempfile.stat().st_mode)[-3:] != "600"

    write_json_file(tempfile, {"test": "data"})
    assert oct(tempfile.stat().st_mode)[-3:] == "600"


def test_file_round_trip(tmp_path):
    """Test file permissions."""
    tempfile = tmp_path / "test.json"
    write_json_file(tempfile, {"test": "data"})
    assert tempfile.is_file()
    assert oct(tempfile.stat().st_mode)[-3:] == "600"
    assert read_json_file(tempfile) == {"test": "data"}


def test_json_dumps_float_subclass() -> None:
    """Test the json dumps a float subclass."""

    class FloatSubclass(float):
        """A float subclass."""

    assert json_dumps({"c": FloatSubclass(1.2)}) == '{"c":1.2}'


def test_json_dumps_tuple_subclass() -> None:
    """Test the json dumps a tuple subclass."""

    tt = time.struct_time((1999, 3, 17, 32, 44, 55, 2, 76, 0))

    assert json_dumps(tt) == "[1999,3,17,32,44,55,2,76,0]"


def test_json_dumps_named_tuple_subclass() -> None:
    """Test the json dumps a tuple subclass."""

    class NamedTupleSubclass(NamedTuple):
        """A NamedTuple subclass."""

        name: str

    nts = NamedTupleSubclass("a")

    assert json_dumps(nts) == '["a"]'
