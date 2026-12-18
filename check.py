import bot as b
from pathlib import Path

def test():
    totals=[]
    for group in [ [a['name'] for a in b.DATA],
        'сфинкс дискобол латы гомер лютня сократ венеция мане примулами кипарисы'.split(),
        'египит дискабол доспехи рембрант вермер сократ тернер манэ сизанн вангог'.split() ]:
        totals.append([sum(b.search(q,f)==[i] for i,q in enumerate(group))
                       for f in (False,True)])
    print(totals)
    for q in ['поезд','кино','пицца','!!!','']:
        assert not b.search(q)
    for s in ['home','list','map','about','ticket','find','???']+[
        f'p{i}{j}' for i in range(10) for j in range(2)]:
        t,r,p=b.reply(s)
        assert t and r and len(t)<1024
        if p: assert (b.ROOT/p).read_bytes().startswith(b'\xff\xd8')
    events=[]
    original=b.api
    try:
        b.api=lambda method,*a,**kw:events.append(method)
        for action in ['map','p00','p01']:
            b.handle(dict(callback_query=dict(id='test',data=action,
                message=dict(chat=dict(id=1,type='private')))))
        assert events==['answerCallbackQuery','sendLocation','sendMessage',
                        'answerCallbackQuery','sendPhoto']+['answerCallbackQuery','sendPhoto']
    finally: b.api=original
    print('OK')
if __name__=='__main__':test()
