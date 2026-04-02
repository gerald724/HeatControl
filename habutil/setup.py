#!/usr/bin/env python

from setuptools import setup

setup(name='habutil',
      version='1.0',
      # list folders, not files
      packages=['habutil',
                'habutil.test'],
      scripts=['habutil/bin/util_script.py'],
      package_data={'habutil': ['data/HeatControlParams.yml']},
      )