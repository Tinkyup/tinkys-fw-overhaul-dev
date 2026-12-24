"""The settings of native12/mount_capes_table.py for the offline model: python3 survey.py OUT.pkl choose.py"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../native12'))
from mount_capes_table import BODIES,CLASSES,RAISE
from fit import tuner,raised
OVR={}
MCOL={a+s:raised(u) for a,u in RAISE.items() for s in('','a','b','m')}
def TUNE_FOR(body):
    k=BODIES.get(body);return tuner(*CLASSES[k]) if k else None
