import re,sys,urllib.parse,urllib.request
def query(defn, linha, coluna, incr, arquivos, sel, out):
    pairs=[('Linha',linha),('Coluna',coluna),('Incremento',incr)]
    pairs+= [('Arquivos',a) for a in arquivos]
    for k,vs in sel.items():
        for v in vs: pairs.append((k,v))
    pairs+=[('formato','prn'),('mostre','Mostra')]
    body=urllib.parse.urlencode(pairs,encoding='latin1').encode()
    r=urllib.request.urlopen(urllib.request.Request('http://tabnet.datasus.gov.br/cgi/tabcgi.exe?'+defn,data=body),timeout=300)
    h=r.read().decode('latin1')
    m=re.search(r'<PRE>(.*?)</PRE>',h,re.S|re.I)
    txt=m.group(1) if m else h
    open(out,'w').write(txt); return txt
if __name__=='__main__':
    pass
