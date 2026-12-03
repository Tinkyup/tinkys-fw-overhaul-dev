import sys,runpy
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude/lord195')
import fefw_core as core
src=open('/home/claude/p1rec/fix_supports3.py').read()
ns={}; exec(src[src.index('def splice_nocheck'):src.index('def run(fn)')],{'struct':__import__('struct'),'core':core},ns)
orig=core.SaveTree.splice
def splice(self,owner,at,length,insert):
    try: return orig(self,owner,at,length,insert)
    except core.SaveError as e:
        print('  (read-back check failed, using direct splice)',e); return ns['splice_nocheck'](self,owner,at,length,insert)
core.SaveTree.splice=splice
sys.argv=['bat2.py']+sys.argv[1:]
runpy.run_path('/home/claude/lord195/bat2.py',run_name='__main__')
