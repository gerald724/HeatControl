import os
import platform
import glob
from datetime import datetime, timedelta

# default dictionary für unser NAS Laufwerk 
KleinNAS = {"Windows": "//KleinNAS/", "Linux": "/mnt/"}

class NetDrive :
    def __init__ (self, dict) :
        self.os = platform.system()
        self.pathprefix = dict[self.os]

    def filePath (self, fname) :
        return self.pathprefix + fname

    # 
    def getLatest (self, fname) :
        files = glob.glob(self.filePath(fname))
        iter = 0
        if len(files) == 0:
            return '', datetime(2000,1,1)       # some very old timestamp
        for fname in files:
            st = os.stat(fname)    
            mtime = datetime.fromtimestamp(st.st_mtime)
            if iter == 0 or mtime > maxTime:
                maxTime = mtime
                found = iter
            iter += 1
        return (files[found], maxTime)
