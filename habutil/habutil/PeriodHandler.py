#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Jan 09 19:01:07 2022

@author: Gerald Klein
"""

import argparse
from datetime import datetime
from dateutil.relativedelta import relativedelta

class PeriodHandler :
    def __init__ (self):
        pass

    def register_args (self, parser) :
        parser.add_argument('--period', nargs='?',default="", help="<from>-<to> dates")
        parser.add_argument('--p_repeat', nargs='?',default="y", help="y - yearly, m - monthly, w - weekly, d - daily")
        parser.add_argument('--p_num', nargs='?',type=int, default=1, help="number of repeats")
        parser.add_argument('--interval', nargs='?',default="", help="what period back from now (SQL syntax)")

    def init_periods (self, args) :
        sfrom, sto = args.period.split('-')
        self.dfrom = datetime.strptime(sfrom + ' 00:00:00', '%d.%m.%Y %H:%M:%S')
        self.dto = datetime.strptime(sto + ' 23:59:59', '%d.%m.%Y %H:%M:%S')
        self.repeat = args.p_repeat
        self.num = args.p_num
        self.interval = args.interval

    def count (self) :
        return self.num

    def lenght (self):
        delta = self.dto - self.dfrom
        return delta.days 

    def sql_date (self, d) :
        return d.strftime('\'%Y-%m-%d %H:%M:%S\'')

    def sql_crit (self, num, attname) :
        delta = 0
        if   self.repeat == 'y' : delta = relativedelta (years=num)
        elif self.repeat == 'm' : delta = relativedelta (months=num)
        elif self.repeat == 'w' : delta = relativedelta (days=num*7)
        elif self.repeat == 'd' : delta = relativedelta (days=num)
        return "({0} > {1} and {0} < {2})".format (attname, self.sql_date (self.dfrom + delta), self.sql_date (self.dto + delta)) 
