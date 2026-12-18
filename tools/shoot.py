import json,base64
from playwright.sync_api import sync_playwright
d=json.load(open('art.json'));S='/home/claude/site/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page()
    g.set_content('<body></body>');g.add_script_tag(path=S+'js/fabric.js')
    js='''([t,pal,s,w,h,bg,q])=>{const R=Fabric.decode(t);const c=document.createElement('canvas');c.width=w||R[0].length*s;c.height=h||R.length*s;const x=c.getContext('2d');x.fillStyle=bg;x.fillRect(0,0,c.width,c.height);
    let P=pal.slice();if(w){P.push('#8e1f2b');const C=Math.ceil(w/s),H=Math.ceil(h/s)+1,G=[];const ox=Math.round((C-R[0].length)/2),oy=Math.round((H-R.length)/2);for(let r=0;r<H;r++){const l=[];for(let i=0;i<C;i++){const v=(R[r-oy]||[])[i-ox];l.push(v==null||v<0?P.length-1:v)}G.push(l)}Fabric.draw(x,G,P,s,0,0)}else Fabric.draw(x,R,P,s,0,0);return c.toDataURL('image/webp',q)}'''
    def save(n,a): open(S+'img/'+n,'wb').write(base64.b64decode(g.evaluate(js,a).split(',')[1]))
    for k,t in d['out'].items(): save(k+'.webp',[t,d['ap'],11,0,0,'#2b1a10',.74])
    pass
    b.close()
