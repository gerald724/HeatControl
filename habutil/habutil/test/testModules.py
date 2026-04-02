#!/usr/bin/env python

"""
test code for NetDrive module

can be run with py.test
"""

import os
from pathlib import Path

import pytest

from util  import NetDrive
from util  import ConfigReader

# fixture that creates and removes a file with some test lines in it.
@pytest.fixture(scope='module')
def demo_config_path():
    """
    Fixture to generate a file with some sample data in it
    """
    nd = NetDrive ({"Windows": "//KleinNAS/", "Linux": "/mnt/"})
    tmp_dir = nd.filePath("_temp_test")
    os.mkdir(tmp_dir)
    tmp_conf_file = tmp_dir + "/test.yml"
    with open(temp_conf_file, 'w') as outfile:
        outfile.write("""DAY_Wed:
ROM_Gerald:
    target_temp: 18
ROM_Bad: 
    target_temp: 23
    corridor: 0.5
    cyclelen: 30
    night_start: 21
""")
    yield "_temp_test/*.yml"_
    # at "teardown", the file and directory will be removed
    os.remove(tmp_conf_file)
    os.remove(tmp_dir)


def test_reader(demo_config_path):
    """ test an actual file """
    nd = NetDrive ({"Windows": "//KleinNAS/", "Linux": "/mnt/"})
    cr = ConfigReader(demo_config_path, nd)

    val = cr.getVar ("target_temp", "Gerald", 10)
    expected = 18
    assert val == expected 

    val = cr.getVar ("corridor", "Bad", 10)
    expected = 0.5
    assert val == expected 



