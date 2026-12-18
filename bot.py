import json, time, re, secrets, urllib.request, urllib.error
from pathlib import Path
from difflib import get_close_matches

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT/'catalog.json').read_text(encoding='utf8'))
SITE = 'https://www.metmuseum.org/plan-your-visit'
TICKET = 'https://engage.metmuseum.org/admission/'
MAP = 'https://www.google.com/maps/search/?api=1&query=40.77944,-73.96311'
NAME = 'Два взгляда · Гид по The Met'
INFO = ('Независимый учебный гид по коллекции Метрополитен-музея '
        'в Нью-Йорке. В музее можно увидеть искусство разных эпох, '
        'от Древнего Египта до современной живописи.\n\n'
        'Здесь 10 авторских подборок. Проверяйте наличие работ '
        'в залах по ссылке «Об экспонате».')
HELP = 'Введите имя или тему, например «Тёрнер», «море» или «доспехи».'

def button(text, action):
    key = 'url' if action.startswith('https://') else 'callback_data'
    return {'text':text, key:action}

home = [button('⌂  Главное меню','home')]
menu = [[button('🖼  Экспозиции  ·  10','list')],
        [button('🔎 Поиск','find'),button('🏛 О музее','about')],
        [button('📍 Как добраться?','map'),button('🎟 Билеты','ticket')]]

def words(s):
    return re.findall('[а-яa-z0-9]+',s.lower().replace('ё','е'))

def search(query, fuzzy=True):
    q = words(query)
    if not q: return []
    hits, near = [], []
    for i,a in enumerate(DATA):
        index = words(a['name']+' '+a['keys']+' '+
                      ' '.join(x['title'] for x in a['photos']))
        if all(w in index for w in q): hits.append(i)
        elif fuzzy and all(len(w)>=4 and get_close_matches(
                w,index,1,0.75) or w in index for w in q):
            near.append(i)
    return hits or near

def reply(s):
    if s in ('/start','home','/menu'):
        return 'ДВА ВЗГЛЯДА\n\nВыберите тему и сравните два экспоната. '+HELP,menu,'cover.jpg'
    if s=='about':
        return INFO,[[button('Сайт музея ↗',SITE)],home],None
    if s=='map':
        return ('The Met Fifth Avenue\n1000 Fifth Avenue, Нью-Йорк, США\n'
                'Главный вход у 82-й улицы.'),[[button('На карте ↗',MAP)],home],None
    if s=='ticket':
        return ('🎟  Входной билет\n\nНа сайте музея выберите The Met Fifth Avenue, '
                'дату и число гостей. Сверьте цену перед оплатой. '
                'Бот не принимает платежи.'),[[button('Купить билет ↗',TICKET)],
                [button('Условия посещения ↗',SITE)],home],None
    if s=='find': return HELP,[home],None
    if re.fullmatch('p[0-9][01]',s):
        i,j = map(int,s[1:])
        a = DATA[i]
        f = a['photos'][j]
        title = f"{i+1:02}  /  {a['name']}    •    {j+1} из 2\n\n{f['title']}"
        rows = [[button(['Второе фото →','← Первое фото'][j],f'p{i}{1-j}')],
                [button('Об экспонате ↗',f['url'])],
                [button('Все темы','list'),button('Билеты','ticket')],home]
        return title+'\n\n'+a['desc']+'\n\nThe Met · Open Access',rows,'photos/'+f['id']+'.jpg'
    ids = range(len(DATA)) if s=='list' else search(s)
    rows = [[button(f"{i+1:02}   {DATA[i]['name']}",f'p{i}0')] for i in ids]
    label = 'Экспозиции  /  Выберите тему' if s=='list' else 'Возможно, вы искали'
    if not rows:
        label = 'Ничего не найдено. '+HELP
        rows = [[button('Все темы','list')]]
    return label,rows+[home],None

def api(method, file=None, **fields):
    if not fields and not file:
        with urllib.request.urlopen(BASE+method,timeout=20) as response:
            return json.load(response)['result']
    boundary = secrets.token_hex(16)
    parts = []
    for key,value in fields.items():
        if not isinstance(value,str):
            value = json.dumps(value,ensure_ascii=False)
        parts.append((f'Content-Disposition: form-data; name="{key}"\r\n\r\n'+value).encode())
    if file:
        field = b'avatar' if method=='setMyProfilePhoto' else b'photo'
        parts.append(b'Content-Disposition: form-data; name="'+field+b'"; filename="art.jpg"\r\n'
                     b'Content-Type: image/jpeg\r\n\r\n'+(ROOT/file).read_bytes())
    mark = b'--'+boundary.encode()
    body = b''.join(mark+b'\r\n'+x+b'\r\n' for x in parts)+mark+b'--\r\n'
    req = urllib.request.Request(BASE+method,body,
          {'Content-Type':'multipart/form-data; boundary='+boundary})
    with urllib.request.urlopen(req,timeout=45) as response:
        return json.load(response)['result']

def handle(u):
    cb = u.get('callback_query')
    msg = cb.get('message') if cb else u.get('message')
    if not msg or msg['chat']['type']!='private': return
    chat = msg['chat']['id']
    if cb: api('answerCallbackQuery',callback_query_id=cb['id'])
    action = cb['data'] if cb else msg.get('text','').strip()[:100]
    if action=='map':
        api('sendLocation',chat_id=chat,latitude=40.77944,longitude=-73.96311)
    text,rows,photo = reply(action)
    args = dict(chat_id=chat,reply_markup={'inline_keyboard':rows})
    if photo: api('sendPhoto',photo,caption=text,**args)
    else: api('sendMessage',text=text,**args)

def run():
    global BASE
    import tkinter as tk
    from tkinter import simpledialog,messagebox
    window = tk.Tk()
    window.withdraw()
    class TokenDialog(simpledialog.Dialog):
        def body(self,box):
            tk.Label(box,text='Токен @Museumr_bot из @BotFather',pady=12).pack()
            self.field=tk.Entry(box,show='*',width=55)
            self.field.pack(padx=14)
            def paste(event=None):
                try:
                    value=self.clipboard_get().strip()
                except tk.TclError:
                    messagebox.showinfo(NAME,'Скопируйте токен из Telegram.',parent=self)
                    return 'break'
                self.field.delete(0,'end')
                self.field.insert(0,value)
                return 'break'
            tk.Button(box,text='Вставить из буфера',command=paste).pack(pady=12)
            self.field.bind('<Button-3>',paste)
            self.field.bind('<Control-KeyPress>',lambda e:paste() if e.keycode==86 else None)
            return self.field
        def apply(self):
            self.result=self.field.get()
    token = TokenDialog(window,'Два взгляда · Вход').result
    if not token: return
    if not re.fullmatch(r'[0-9]+:[\w-]+',token.strip()):
        messagebox.showerror(NAME,'Проверьте формат токена.')
        return
    BASE = 'https://api.telegram.org/bot'+token.strip()+'/'
    try:
        user = api('getMe')['username']
        if user.lower()!='museumr_bot':
            messagebox.showerror(NAME,'Нужен токен @Museumr_bot')
            return
        if api('getWebhookInfo')['url']:
            messagebox.showerror(NAME,'У бота уже подключён webhook. Настройки сохранены.')
            return
    except Exception as e:
        reason = type(e).__name__
        if isinstance(e,urllib.error.HTTPError):
            try: reason=json.loads(e.read()).get('description','').replace(token.strip(),'***')
            except ValueError: pass
        messagebox.showerror(NAME,'Telegram '+str(getattr(e,'code',''))+' '+reason)
        return
    if messagebox.askyesno(NAME,'Применить оформление @Museumr_bot? Обновятся имя, описание, команды и аватар. Имя пользователя останется прежним.'):
        for method,args in [
            ('setMyName',dict(name=NAME)),
            ('setMyDescription',dict(description=INFO+'\n\nНажмите «Запустить», чтобы выбрать первую пару.')),
            ('setMyShortDescription',dict(short_description='Учебный гид по The Met • 10 тем, 20 экспонатов, билеты и карта Нью-Йорка.')),
            ('setMyCommands',dict(commands=[dict(command='start',description='Открыть гид'),dict(command='menu',description='Главное меню')])),
            ('setMyProfilePhoto',dict(file='avatar.jpg',photo=dict(type='static',photo='attach://avatar')))]:
            try: api(method,**args)
            except Exception as e: print('Не обновлено',method,getattr(e,'code',''))
    print('Работает @'+user+'  •  Для остановки закройте окно.',flush=True)
    (ROOT/'status.txt').write_text('Подключён @'+user+' '+time.ctime(), encoding='utf8')
    offset = 0
    while True:
        try:
            updates = api('getUpdates',offset=offset,timeout=25,
                          allowed_updates=['message','callback_query'])
            for u in updates:
                offset = u['update_id']+1
                handle(u)
        except Exception as e:
            code = getattr(e,'code',None)
            print('Ошибка',code or type(e).__name__,flush=True)
            if code in (401,404,409): break
            time.sleep(5)

if __name__=='__main__':
    run()
