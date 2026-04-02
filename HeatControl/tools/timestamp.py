#!/usr/bin/env python
import sys
import datetime


def main(): 
    for content in sys.stdin :
        content = content.strip(" \n\r")
        if (len(content) > 0) :
            stime = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            sys.stdout.write (stime + ","+ content + "\n")
            sys.stdout.flush()
                    
        
if __name__ == '__main__':
    main()     
