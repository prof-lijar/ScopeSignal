"""Render a short captioned walkthrough from genuine offline trace data.
Requires Debian console DejaVu PSF fonts. Output QuickTime PNG video.
The walkthrough is explicitly labeled offline; record live UI for final submission.
"""
import gzip
import json
import struct
import textwrap
import zlib
from pathlib import Path

W,H=1280,720
BG=(244,246,241); INK=(28,41,37); GREEN=(22,61,48); MUTED=(93,111,101); WHITE=(255,255,255); ACCENT=(195,228,161); GOLD=(249,228,163)
FONT_ROOT=Path('/usr/share/consolefonts')

class Font:
    def __init__(self,size,bold=False):
        name=f'Lat15-DejaVu{"Bold" if bold else ""}{size}.psf.gz'
        raw=gzip.decompress((FONT_ROOT/name).read_bytes())
        _,_,offset,_,_,self.stride,self.height,self.width=struct.unpack('<8I',raw[:32])
        self.data=raw[offset:]; self.rowbytes=(self.width+7)//8

NORMAL=Font('30x16'); MEDIUM=Font('43x24',True); LARGE=Font('59x32',True)

class Frame:
    def __init__(self): self.pixels=bytearray(bytes(BG)*(W*H))
    def rect(self,x,y,w,h,color):
        row=bytes(color)*w
        for j in range(y,y+h): self.pixels[(j*W+x)*3:(j*W+x+w)*3]=row
    def text(self,x,y,content,font=NORMAL,color=INK):
        for ch in content:
            glyph=ord(ch) if 32<=ord(ch)<127 else ord('?')
            start=glyph*font.stride
            for j in range(font.height):
                for i in range(font.width):
                    if font.data[start+j*font.rowbytes+i//8] & (128>>(i%8)):
                        xx=x+i;yy=y+j
                        if 0<=xx<W and 0<=yy<H:
                            offset=(yy*W+xx)*3; self.pixels[offset:offset+3]=bytes(color)
            x+=font.width
    def lines(self,x,y,text,width=64,font=NORMAL,color=INK):
        for line in textwrap.wrap(text,width):
            self.text(x,y,line,font,color);y+=font.height+8
        return y
    def png(self):
        def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
        raw=b''.join(b'\0'+self.pixels[i*W*3:(i+1)*W*3] for i in range(H))
        return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')


def render(number,heading,subtitle,body,record=None):
    f=Frame();f.rect(0,0,W,94,GREEN);f.text(42,14,'ScopeSignal',MEDIUM,WHITE);f.text(900,32,'OFFLINE REFERENCE',NORMAL,ACCENT)
    f.text(42,119,heading,LARGE,GREEN);f.lines(45,191,subtitle,72,NORMAL,MUTED)
    f.rect(42,253,1196,340,WHITE);f.rect(42,253,7,340,(119,162,111))
    y=274
    if record:
        f.rect(67,y,220,40,GOLD if record['status']=='draft' else ACCENT);f.text(79,y+5,record['status'].upper(),NORMAL,GREEN);y+=53
        if record.get('event'):y=f.lines(68,y,record['event']['text'],68,NORMAL,INK)+5
        if record.get('impact'):
            impact=record['impact']; y=f.lines(68,y,f"{impact['hours']}h extra  |  KRW {impact['fee_krw']:,}  |  {impact['overflow_hours']}h over capacity",66,NORMAL,GREEN)+4
    f.lines(68,y,body,69,NORMAL,INK)
    f.rect(42,628,1196,4,(219,226,218));f.rect(42,628,int(1196*number/9),4,(88,139,94));f.text(43,649,f'{number:02}/09  |  Actual offline policy replay  |  Team ScopeSignal',NORMAL,MUTED)
    return f.png()


def atom(kind,data): return struct.pack('>I4s',8+len(data),kind)+data

def full(kind, data, flags=0): return atom(kind,struct.pack('>I',flags)+data)

def u32(*nums):return struct.pack('>'+('I'*len(nums)),*nums)

def u16(*nums):return struct.pack('>'+('H'*len(nums)),*nums)


def movie(frames,durations):
    # One PNG intra-frame per scene, with a variable-duration sample table.
    scale=1000; times=[d*scale for d in durations]; total=sum(times)
    matrix=u32(0x10000,0,0,0,0x10000,0,0,0,0x40000000)
    ftyp=atom(b'ftyp',b'qt  '+u32(0)+b'qt  ')
    offset=len(ftyp)+8; offsets=[]
    for frame in frames:offsets.append(offset);offset+=len(frame)
    mdat=atom(b'mdat',b''.join(frames))
    mvhd=full(b'mvhd',u32(0,0,scale,total,0x10000)+u16(0x100,0)+u32(0,0)+matrix+u32(0,0,0,0,0,0,2))
    tkhd=full(b'tkhd',u32(0,0,1,0,total,0,0)+u16(0,0,0,0)+matrix+u32(W<<16,H<<16),7)
    mdhd=full(b'mdhd',u32(0,0,scale,total)+u16(0,0))
    hdlr=full(b'hdlr',b'mhlrvidesup '+u32(0,0)+b'VideoHandler\0')
    vmhd=full(b'vmhd',u16(0,0,0,0),1)
    url=full(b'url ',b'',1);dref=full(b'dref',u32(1)+url);dinf=atom(b'dinf',dref)
    # Standard VisualSampleEntry for the PNG codec in QuickTime.
    compressor=b'PNG'; name=bytes([len(compressor)])+compressor+bytes(31-len(compressor))
    entry=atom(b'png ',bytes(6)+u16(1,0,0)+u32(0,0,0)+u16(W,H)+u32(0x00480000,0x00480000,0)+u16(1)+name+u16(24,0xffff))
    stsd=full(b'stsd',u32(1)+entry)
    stts=full(b'stts',u32(len(times))+b''.join(u32(1,d) for d in times))
    stsc=full(b'stsc',u32(1,1,1,1))
    stsz=full(b'stsz',u32(0,len(frames))+b''.join(u32(len(f)) for f in frames))
    stco=full(b'stco',u32(len(offsets))+b''.join(u32(o) for o in offsets))
    stss=full(b'stss',u32(len(frames))+b''.join(u32(i+1) for i in range(len(frames))))
    stbl=atom(b'stbl',stsd+stts+stsc+stsz+stco+stss)
    minf=atom(b'minf',vmhd+dinf+stbl);mdia=atom(b'mdia',mdhd+hdlr+minf)
    return ftyp+mdat+atom(b'moov',mvhd+atom(b'trak',tkhd+mdia))


def main():
    records=json.loads(Path('submission/offline-traces.json').read_text())['records']
    lookup={r['event']['id']:r for r in records if 'event' in r}
    scenes=[
      ('Meet Minji','Independent web developer. Friday launch.','Five hours remain. Her rate is KRW 90,000/hour. She allows one hour of courtesy work. ScopeSignal watches client requests and prepares grounded change requests.',None,14),
      ('A small addition?','The client asks for payment checkout.','Scope S4 excludes checkout. The quote offers separate work and preserves the existing launch date. The draft stays pending for human approval.',lookup['e01'],20),
      ('Same request, no noise','The client repeats the intent in different words.','The requested feature is already known. No additional draft or notification is generated.',lookup['e02'],13),
      ('The client corrects it','Checkout is withdrawn. Analytics is requested.','Previous quote superseded. The new estimate is two hours and KRW 180,000, within schedule capacity.',lookup['e03'],17),
      ('A human declines','Minji chooses not to approve the analytics quote.','The local outbox remains empty. Repeating this request will not create a new draft.',None,13),
      ('Cancellation is respected','Authentication request is withdrawn.','The previously pending draft is revoked. Stale approvals are blocked.',lookup['e08'],13),
      ('Unknown work is held','There is no estimate for the warehouse integration.','The application holds the event for manual review. It never invents hours or a fee.',lookup['e09'],13),
      ('Personal limits matter','Minji changes the courtesy allowance to three hours.','The same two-hour analytics request now fits her preferences. No quote notification is needed.',lookup['e10'],15),
      ('Evidence and control','Auditable decisions from event through approval.','Offline reference: 10/10 scenario expectations, 11 audit records, six passing regression tests. Live Gemini execution must be verified before final submission.',None,16),
    ]
    frames=[render(i+1,*scene[:4]) for i,scene in enumerate(scenes)]
    Path('submission/ScopeSignal-offline-demo.mov').write_bytes(movie(frames,[s[4] for s in scenes]))
    print('Demo timeline:',sum(s[4] for s in scenes),'seconds')
    Path('/tmp/scopesignal-preview.png').write_bytes(frames[1])

if __name__=='__main__':main()
