# klasmens met huid die in de mouw doorloopt tot de elleboog (naam k5pa enz.), schrijft naar MENSUIT/<naam>pa.mens
import inspect,textwrap,sys,time,os
import maak
_s=textwrap.dedent(inspect.getsource(maak.Figuur.draag));assert _s.count('(s.L.la>1.80)')==1
exec(_s.replace('(s.L.la>1.80)','(s.L.la>%s)'%os.environ.get('HUIDLA','1.05')),maak.__dict__);maak.Figuur.draag=maak.__dict__.pop('draag')
_o=maak.Figuur.schrijf
maak.Figuur.schrijf=lambda s,pad=None:_o(s,maak.M0+os.environ.get('MENSUIT','afv')+f'/{s.naam}pa.mens')
from klasmens import *
if __name__=='__main__':
    for n in sys.argv[1:]:t=time.time();KL[n]();print(n+'pa',round(time.time()-t),'s',flush=True)
