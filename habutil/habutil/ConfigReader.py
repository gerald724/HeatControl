#!/usr/bin/env python3
"""
Created on Fri Oct 23 16:24 2021

@author: Gerald
"""

import os
from datetime import datetime, timedelta
import glob
from habutil  import NetDrive

import yaml
from yaml import Loader

def validateGreater (keyname) :
    if not '_' in keyname : return False
    key, para = keyname.split('_', 1)
    return key == "GRT" and datetime.today().strftime('%Y%m%d') > para

def validateSmaller(keyname) :
    if not '_' in keyname : return False
    key, para = keyname.split('_', 1)
    return key == "SMA" and datetime.today().strftime('%Y%m%d') < para

def validateWeekday(keyname) :
    if not '_' in keyname : return False
    key, para = keyname.split('_', 1)
    return key == "DAY" and datetime.today().strftime('%a') in para

def validateRoom(keyname, room) :
    if not '_' in keyname : return False
    key, para = keyname.split('_', 1)
    return key == "ROM" and room in para

def searchDict (tree, var, room) :
    if isinstance (tree, dict) :
        for k, v in tree.items() :
            if (validateGreater (k)) :
                ret = searchDict(v,var, room)
                if ret != None :
                    return ret
        for k, v in tree.items() :
            if (validateSmaller(k)) :
                ret = searchDict(v,var, room)
                if ret != None :
                    return ret
        for k, v in tree.items() :
            if (validateWeekday(k)) :
                ret = searchDict(v,var, room)
                if ret != None :
                    return ret
        for k, v in tree.items() :
            if (validateRoom(k, room)) :
                ret = searchDict(v,var, room)
                if ret != None :
                    return ret
    if var in tree :
        return tree[var]
    else :
        return None



class ConfigReader:
    def __init__ (self, confFile, net_drive):
        self.last_directory_check = datetime(2020,1,1)
        self.last_file_read = self.last_directory_check
        self.fname = confFile
        self.net_drive = net_drive

    def getVar(self, vName, room, default) :
        self.refreshFileData()
        val = searchDict (self.dict, vName, room)
        if (val == None) :
            val = default
        return val

    def getTimeVar(self, vName, room, default) :
        val = self.getVar (vName, room, default)
        if isinstance(val, int) :
            return datetime (1970,1,1,val)
        else :
            return datetime.strptime(val, "%H:%M")


    def refreshFileData(self) :
        # to avoid permanent directory searches, check is done only every 5 minutes
        timelimit = self.last_directory_check + timedelta(minutes=5)
        if (timelimit < datetime.now()) :
            (new_file_name, new_file_time) = self.net_drive.getLatest (self.fname)
            # only read file if it was modified
            if new_file_time > self.last_file_read:
                yaml_file = open(new_file_name, 'r')
                self.dict = yaml.load(yaml_file, Loader)
                self.last_file_read = new_file_time
            self.last_directory_check = datetime.now()

