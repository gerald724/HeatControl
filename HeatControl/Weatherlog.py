#!/usr/bin/env python
import sys
from habutil import MySQLdatabase

def main():
    db = MySQLdatabase.HeatControlDataBase()
    
    arduino = open('/dev/ttyUSB0', 'r')

    for content in arduino :
        print (content)
        content = content.strip(" \n\r")
        if (len(content) > 0) :
            list = content.split(",")
            temp = list[0].split(" ")[0]
            pres = list[1].split(" ")[0]
            hum = list[2].split(" ")[0]
            db.create_weatherlog(temp, hum, pres)
              
if __name__ == '__main__':
    main()     


