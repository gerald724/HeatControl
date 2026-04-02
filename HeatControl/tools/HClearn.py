#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Mar 18 17:04:07 2021

@author: pi
"""

import sys
import os
from mysql.connector import connect, Error

import argparse

# aufrufparameter:
# Raumauswahl: -room=xx default alle sonst xx
# Intervall:   -interval=xx default "2 DAY" sonst xx
# Ausgabe:     -target=xx default Display sonst ftp möglich

parser = argparse.ArgumentParser(description='HClearn argument parser')
parser.add_argument('--room', nargs='?',default='Wohnen,Kochen,Bad,Gerald', help='for which room shall al plot be generated')
parser.add_argument('--interval', nargs='?',default="3 DAY", help="what period back from now shall teh plot show (SQL syntax)")
args=parser.parse_args()

conn = connect(host="KleinNAS", port=3307, user="guestHAB", passwd="1234_aAaAaA", db="localHAB")
cursor = conn.cursor()

roomlist = args.room.split(',')

for room in roomlist :
    sqlstr = 'select time, temp, (heattime/ cyclelen) as heatrate from Cycles '\
    'where room=\'{0}\' and time > DATE_ADD(NOW(),INTERVAL -{1})'.format(room,args.interval)
    cursor.execute(sqlstr);

    rows = cursor.fetchall()
    bHeatup = False
    sumtemp = 0
    sumtime = 0
    for row in rows :
        dtime, temp, rate = row
        if bHeatup:
            if rate < 1:
                delta = dtime - starttime
                sumtime += delta.seconds / 3600  # Summe der Vollheizphasen in Stunden
                sumtemp += temp - starttemp      # Summe der erreichten Aufheizungen in Grad
                bHeatup = False
        else:
            if rate == 1:
                starttime = dtime
                starttemp = temp
                bHeatup = True
                
    print ("Room: {0} Heattime: {1:,.2f} Heatup: {2:,.2f} Heatrate {3:,.2f}".format(room, sumtime, sumtemp, sumtemp/sumtime))
    
    
        
