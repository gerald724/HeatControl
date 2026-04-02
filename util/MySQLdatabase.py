#!/usr/bin/env python3
"""
Created on Fri Mar 12 11:39:05 2021

@author: Gerald
"""
import platform
bNoMock = platform.system() == "Linux"

import sys
from datetime import datetime
from mysql.connector import connect, Error

class HeatControlDataBase :
    def __init__ (self, bForce = False):
        global bNoMock
        self.conn = None
        self.cache = []
        if bForce:
            bNoMock = True
        if bNoMock :
            try:
                self.conn = connect(host="192.168.178.34", port=3307, user="localHAB", password="Python_73-pI", database="localHAB")
            except Error as e:
                print("{0}: {1}".format(self.now(), e), file=sys.stdout)
        else :
            print("DB init")

#-----------------------------------------------------
#   general execution method for all INSERT statements
#-----------------------------------------------------
    def create(self, sql ):
        global bNoMock
        if bNoMock :
            from mysql.connector import connect, Error
            if self.conn == None:       # connection lost last time - try reconnect and flush cache
                try:
                    self.conn = connect(host="192.168.178.34", port=3307, user="localHAB", password="Python_73-pI", database="localHAB")
                    cur = self.conn.cursor()
                    for i in range (0, len(self.cache)-1):
                        cur.execute(self.cache[i])
                    self.conn.commit()
                    print ("SQL cache: {} records flushed".format(len(self.cache)))
                    self.cache.clear()
                      
                except Error as e:
                    print("{0}: Reconnect: {1}".format(self.now(), e), file=sys.stdout)

            try:
                cur = self.conn.cursor()
                cur.execute(sql)
                self.conn.commit()
            except Error as e:
                print("{0}: {1}".format(self.now(), e), file=sys.stdout)
                self.cache.append (sql)
                self.conn = None                # connection lost
            return cur.lastrowid
        else :
            print("DB {0}:{1}".format(self.now(), sql))
            return 0

#-----------------------------------------------------
#   creation of the 4 different record types
#-----------------------------------------------------
    def create_cycle(self, room, delta, heattime, cyclelen, corridor, temp, humidity ):
        sql = ''' INSERT INTO Cycles(time,room,delta,heattime,cyclelen,corridor,temp,humidity)
                  VALUES({now},"{0}",{1},{2},{3},{4},{5},{6}) '''.format(room, delta,heattime,cyclelen,corridor,temp,humidity, now=self.now())
        return self.create (sql)


    def create_weatherlog(self, temp, hum, pres):
        sql = ''' INSERT INTO Weatherlog(time,temperature,humidity,pressure)
                  VALUES({now},{0},{1},{2}) '''.format(temp, hum, pres, now=self.now())
        return self.create (sql)

    def create_enery_counter_log(self, type, time, value):
        sql = ''' INSERT INTO EnergyCounter(Type, Time, Value) VALUES('{0}','{1}',{2:.02f}) '''.format(type, time.strftime('%Y-%m-%d %H:%M:%S'), value)
        return self.create (sql)

    def create_error(self, room, errtext ):
        sql = ''' INSERT INTO Error(time,room,text)
                  VALUES({now},"{0}","{1}") '''.format(room, errtext, now=self.now())
        return self.create (sql)

    def now(self):
        return datetime.now().strftime("\"%Y-%m-%d %H:%M:%S\"")

#-----------------------------------------------------
#   General select 
#-----------------------------------------------------
    def Select(self, selString, mockResult = 0):
        global bNoMock
        if bNoMock :
            try:
                cur = self.conn.cursor()
                cur.execute(selString)
                result = cur.fetchall()
                return result
            except Error as e:
                print("{0}: {1}".format(self.now(), e), file=sys.stdout)
                return None
        else :
            print("DB {0}:{1}".format(self.now(), selString))
            return mockResult
