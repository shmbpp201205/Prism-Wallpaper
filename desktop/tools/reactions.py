"""Gesture and return-to-idle regression tests, on the same local index file."""
from view import *

def checks():
    with browser(1280,720,'?test&expression=5&interactive=false') as pg:
        def step(t):pg.evaluate('t=>Prism.test.step(t)',t)
        def event(x,y,button='left'):pg.mouse.click(x,y,button=button)
        def reaction():return pg.evaluate('Prism.motion.index')
        assert reaction()==0
        pg.evaluate('wallpaperPropertyListener.applyUserProperties({expression:{value:4},interactive:{value:false}})')
        assert reaction()==0
        s=status(pg)
        x,y=s['face']
        event(x-190,y)
        event(x,y+100)
        event(x,y,'right')
        assert reaction()==0
        pg.keyboard.press('5')
        assert reaction()==0
        event(x,y)
        first=reaction()
        assert first>0
        step(3.82)
        assert reaction()==first
        event(x,y)
        second=reaction()
        assert second>0 and first!=second
        step(.65)
        assert reaction()==second
        step(3.16)
        assert reaction()==second
        step(.33)
        assert reaction()==0
        step(.6)
        assert pg.evaluate('Prism.motion.pose.EyeLOpen===1 && Prism.motion.pose.EyeROpen===1 && Prism.motion.pose.MouthForm===0')
        sequence=[]
        for _ in range(47):
            event(x,y)
            current=reaction()
            assert current and (not sequence or sequence[-1]!=current)
            sequence.append(current)
        assert set(sequence)==set(range(1,6))
        step(4.64)
        assert reaction()==0
        assert status(pg)['err']==0
        item=dict(start=0,first=first,second=second,afterFourSeconds=0,blockedOutside=True,
                  blockedRightButton=True,ignoredProperty=True,noExpressionKeys=True,sequence=sequence)
        print('Reactions valid',item,flush=True)
        (out/'react.json').write_text(json.dumps(item,indent=1))
if __name__=='__main__':checks()
