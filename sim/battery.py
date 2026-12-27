"""Battery life of the band, part by part. Everything here is calculated. Currents are typical values from data sheets where marked D,
times come from the firmware (C) or are assumptions (A). Nothing was measured. Run: python3 sim/battery.py"""
CPU=7.4      # mA  D  nRF52832 running from flash, linear regulator, 3 V. Checked again on 27 Dec 2026 in Nordic's product specification
TX,RX=16.6,11.7 # mA D radio at +4 dBm and receiving, linear regulator. The same
def light(hz=25,level=3,adc_us=45):
    """pulse light: op-amp awake, LED, busy waits. level 1..7 = 7 mA each"""
    on=60+adc_us; busy=2*adc_us+on+40+30
    return {'LED':7*level*on*1e-6*hz*1e3, 'amplifier':.55*(300+busy)*1e-6*hz*1e3, 'processor, light':(CPU+.7)*(busy+25)*1e-6*hz*1e3}
def band(hz=25,level=3,raw=True,linked=False,vibr=5,extra=0,worn=.95,old=False):
    p={k:v*(worn+(1-worn)*40/340) for k,v in light(hz,level).items()}
    p['processor, filters']=CPU*70e-6*hz*1e3                    # A about 4500 cycles a sample
    p['processor, pulse search']=CPU*(5.1e-3 if old else 1.2e-3)*1e3     # C cycles counted from the compiled loop, once a second
    p['looking for the pack']=(CPU+.7)*(8*42e-6 if old else 8*12e-6)*5*1e3 # C missing in the first version of this table
    p['motion bus']=.9*(.36e-3*25+(.15e-3*(25 if old else 5)))*1e3 # A
    p['motion sensor']=24.                                       # D 50 Hz, normal
    p['memory, minutes']=.4
    if raw: p['memory, raw signals']=(20*16*.6e-3/15.5+20*(.36 if old else .12)/124)*1e3+CPU*12e-3/15.5*1e3  # D 0.6 ms a page of 256, 120 ms for 32 KB
    if linked: p['radio']=(RX*.35e-3+TX*.15e-3+3*1.2e-3)/.5*1e3   # A one exchange every 0.5 s
    else: p['radio']=(3*(TX*.376e-3+RX*.25e-3)+3*1.6e-3)/1.1*1e3  # C three channels every 1.1 s
    p['sleep: processor, regulator, charger, memory, cell guard']=1.9+1+2+1+3 # D
    p['cell voltage divider']=3.85/2*1.
    p['motor']=80*vibr/86400*1e3                                  # A seconds a day
    p['app: 5 minutes live a day']=1.2*300/86400*1e3
    p['spread and losses not listed']=extra
    return p
def days(p,mah,use): return mah*use/(sum(p.values())/1e3)/24
if __name__=='__main__':
    n=band(); print('normal day: worn 95 %, light level 3 of 7, no phone nearby'); [print(f'  {k:58s}{v:7.1f} uA') for k,v in n.items()]; s=sum(n.values()); print(f'  {"together":58s}{s:7.1f} uA = {s*24/1e3:.1f} mAh a day = {s*24/1e3*3.85:.0f} mWh a day')
    print('\nlife with the 120 mAh cell'); 
    for name,p,m,u in (('best: bright skin signal, new cell',band(level=2,linked=True),120,.95),('normal',n,120,.88),('bad: brightest light, weak or old cell, 25 % more than calculated',band(level=7,extra=.25*sum(band(level=7).values())),100,.85)): print(f'  {name:66s}{sum(p.values()):5.0f} uA {days(p,m,u):5.1f} days')
    print('\nneeded for 10 days, normal and bad: %.0f and %.0f mAh'%(sum(n.values())*.24/.88,sum(band(level=7,extra=.25*sum(band(level=7).values())).values())*.24/.85))
    print('\nwhat a faster pulse light costs'); 
    for hz in (25,50,100): p=band(hz=hz); print(f'  {hz:3d} readings a second {sum(p.values()):5.0f} uA {days(p,120,.88):5.1f} days')
    print('\nwhat V0.2 changed: %.0f -> %.0f uA'%(sum(band(old=True).values()),s)); p=band(raw=False); print('without the raw log: %.0f uA, %.1f days'%(sum(p.values()),days(p,120,.88)))
    print('\nfull charge of the band, 120 mAh: about %.1f h at 51 mA then 21 mA; the pack gives %.0f mWh for it (50 %% overall) and holds %.0f mWh usable: %.1f charges'%(120*.75/51+120*.25/19,120*3.85/.5,350*3.8*.88,350*3.8*.88/(120*3.85/.5)))
