#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Mar 18 17:04:07 2021

@author: pi
"""

import sys
import os
from mysql.connector import connect, Error

import matplotlib

import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter
from ftplib import FTP
import argparse

# aufrufparameter:
# Raumauswahl: -room=xx default alle sonst xx
# Intervall:   -interval=xx default "2 DAY" sonst xx
# Ausgabe:     -target=xx default Display sonst ftp möglich

parser = argparse.ArgumentParser(description='HeatControlChart argument parser')
parser.add_argument('--room', nargs='?',default='Wohnen,Kochen,Bad,Gerald,Aussen,Druck', help='for which room shall al plot be generated')
parser.add_argument('--interval', nargs='?',default="2 DAY", help="what period back from now shall teh plot show (SQL syntax)")
parser.add_argument('--target', nargs='?',default='screen', choices=['ftp', 'screen', 'file'])
parser.add_argument('--humidity', action='store_true')
args=parser.parse_args()

if args.target == 'file' :
    matplotlib.use('Agg')

if args.target == 'ftp' :
    matplotlib.use('Agg')
    ftp = FTP('wp1109928.server-he.de')
    ftp.login('ftp1109928-hab', '8mq)tZqHdgCYMJoV')

conn = connect(host="KleinNAS", port=3307, user="guestHAB", passwd="1234_aAaAaA", db="localHAB")
cursor = conn.cursor()

if args.humidity :
    second_content="humidity"
else:
    second_content="(heattime * 100 / cyclelen) as heatrate"

roomlist = args.room.split(',')

for room in roomlist :
    print ("Read Data for {0}".format(room))
    if room == 'Druck' :
        sqlstr = 'select time, pressure from Weatherlog '\
        'where time > DATE_ADD(NOW(),INTERVAL -{0})'.format(args.interval)
    else :
        sqlstr = 'select time, temp, {0}, (temp + delta) as target from Cycles '\
        'where room=\'{1}\' and time > DATE_ADD(NOW(),INTERVAL -{2})'.format(second_content, room,args.interval)
    cursor.execute(sqlstr);

    rows = cursor.fetchall()

    print ("Setup plot")
    x = [item[0] for item in rows]
    y = [item[1] for item in rows]
    if room != 'Druck':
        y2 = [item[2] for item in rows]
        y3 = [item[3] for item in rows]

    # create figure and axis objects with subplots()
    fig,ax = plt.subplots(figsize=(20,10))

    ax.plot(x, y, marker="o", color="red")
    if room != 'Druck':
        ax.plot(x, y3, marker="o", color="orange")
    myFmt = DateFormatter("%d.%m. %H:%M")
    ax.xaxis.set_major_formatter(myFmt)
    fig.autofmt_xdate()    
    plt.grid(True)
    ax.set_xlabel("Time",fontsize=14)
    if room == 'Druck':
        ax.set_ylabel("Air Pressure",color="red",fontsize=14)
    else :
        ax.set_ylabel("Temperature",color="red",fontsize=14)
    
    if (room != 'Aussen' and room != 'Druck') :
        ax2=ax.twinx()
        # make a plot with different y-axis using second axis object
        ax2.xaxis.set_major_formatter(myFmt)
        ax2.plot(x, y2, color="blue",marker="o")
        if (args.humidity) :
            ax2.set_ylabel("Humidity",color="blue",fontsize=14)
        else :
            ax2.set_ylabel("Heatrate",color="blue",fontsize=14)
            ax2.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter())

    plt.title("Room: {0}".format(room))
    #plt.legend()

    if args.target == 'ftp' or args.target == 'file':
        plotfilename = "{1}/charts/Chart_{0}.png".format(room, os.path.dirname(os.path.realpath(__file__)))
        print ("Saving file {0}".format(plotfilename))
        plt.savefig(plotfilename)
        plt.clf()

    if args.target == 'ftp':

        # ftp.cwd('../www/hab')
        uploadfile= open(plotfilename, 'rb')

        ftp.storbinary('STOR {0}'.format(plotfilename), uploadfile)
        print ("Published: {0}".format(plotfilename))

    if args.target == 'screen':
        plt.show()

if args.target == 'ftp' :
    ftp.quit()

