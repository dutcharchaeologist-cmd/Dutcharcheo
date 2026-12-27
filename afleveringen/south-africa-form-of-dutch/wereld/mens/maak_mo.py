t=open('volkmens_sc.py').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a);t=t.replace(a,b)
r("def armen(m,arm,hands=None):\n","def armen(m,arm,hands=None):\n    if arm=='boekmo':\n        import hand_mo;hand_mo.boekarmen(m,'lo3',mens.lang_);return\n")
r("'lo3sc':'lo3',","'lo3sc':'lo3','lo3mo':'lo3',")
r("naam in('lo3sc','teenstrasc')","naam in('lo3sc','lo3mo','teenstrasc')");r("uit={'lo3sc':.035,","uit={'lo3sc':.035,'lo3mo':.035,");r("taps={'lo3sc':.045,","taps={'lo3sc':.045,'lo3mo':.045,")
r("exec(_l('teenstra'))","exec(_l('lo3').replace('lo3sc','lo3mo').replace(\"arm='schrijf'\",\"arm='boekmo'\"));exec(_l('teenstra'))")
open('volkmens_mo.py','w').write(t)
