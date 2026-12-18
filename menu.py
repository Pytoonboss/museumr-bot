from pathlib import Path
import os, sys, subprocess as sp, tkinter as tk, threading, queue
from tkinter import ttk
import browsers
root=Path(__file__).resolve().parent
py=str(Path(sys.executable).with_name('python.exe'))
app=tk.Tk()
app.title('Два взгляда  ·  Управление проектом')
app.resizable(False,False)
bg='#F6F3EC'
ink='#103638'
red='#95432F'
app.configure(bg=bg)
def label(parent,text,size,color=ink,bold=False):
    return tk.Label(parent,text=text,font=('Segoe UI',size,'bold' if bold else 'normal'),bg=parent['bg'],fg=color,anchor='w')
top=tk.Frame(app,bg=ink,padx=26,pady=18)
top.pack(fill='x')
label(top,'Два взгляда',21,'#FFF6E4',True).pack(anchor='w')
label(top,'Гид по The Met    /    @Museumr_bot',10,'#F5C184').pack(anchor='w')
main=tk.Frame(app,bg=bg,padx=24,pady=16)
main.pack()
buttons=[]
def button(parent,text,fn,color=ink):
    b=tk.Button(parent,text=text,command=fn,font=('Segoe UI',10,'bold'),fg='white',bg=color,activebackground='#346363',activeforeground='white',bd=0,padx=14,pady=9,cursor='hand2')
    buttons.append(b)
    return b
events=queue.Queue()
def invoke(mode):
    return sp.run([py,'-B',str(root/'control.py'),mode],cwd=root,creationflags=sp.CREATE_NO_WINDOW,stdout=sp.PIPE,stderr=sp.PIPE,check=True).stdout
def work(mode):
    try:
        if mode=='start':
            if b'Bot found' in invoke('check'):
                result='Бот уже запущен.'
            else:
                sp.Popen(f'"{py}" -B "{root / "bot.py"}"',cwd=root,creationflags=sp.CREATE_NEW_CONSOLE)
                result='Введите токен в окне бота. Оставьте консоль открытой.'
        elif mode=='test':
            sp.run([py,'-B','check.py'],cwd=root,capture_output=True,check=True,creationflags=sp.CREATE_NO_WINDOW)
            result='Локальные проверки пройдены.'
        else:
            data=invoke(mode)
            if mode=='check':
                result=('Бот запущен' if b'Bot found' in data else 'Бот не запущен')+'   •   '+('Окно Edge открыто' if b'Site found' in data else 'Обычные вкладки закройте через Ctrl+W')
            else:
                result={'bot':'Бот остановлен.','web':'Обычная вкладка закрывается через Ctrl+W.','all':'Команда остановки выполнена.','site':'Открываем сайт · '+browsers.selected()+''}[mode]
        events.put(result)
    except Exception:
        events.put('Не удалось выполнить действие. Откройте инструкцию.')
def run(mode):
    info.config(text='Выполняется…')
    browser.config(state="disabled")
    for b in buttons:b.config(state="disabled")
    threading.Thread(target=work,args=(mode,),daemon=True).start()
    app.after(100,finish)
def finish():
    if events.empty():
        app.after(100,finish)
        return
    info.config(text=events.get())
    browser.config(state="readonly")
    for b in buttons:b.config(state="normal")
label(main,'Браузер',12,ink,True).grid(row=0,column=0,sticky='w')
browser=ttk.Combobox(main,values=list(browsers.choices),state='readonly',font=('Segoe UI',11))
browser.set(browsers.selected())
browser.grid(row=0,column=1,columnspan=2,sticky='ew',padx=4,pady=8)
def save(event):
    browsers.pref.write_text(browser.get(),encoding='utf8')
    info.config(text='Выбрано: '+browser.get()+'  •  Нажмите «Открыть сайт»')
browser.bind('<<ComboboxSelected>>',save)
for i,(name,start,stop,a,b) in enumerate([('Telegram-бот','Запустить бота','Остановить бота','start','bot'),('Сайт музея','Открыть сайт','Закрыть окно Edge','site','web')]):
    label(main,name,12,ink,True).grid(row=i+1,column=0,sticky='w',padx=(0,24),pady=10)
    button(main,start,lambda m=a:run(m)).grid(row=i+1,column=1,sticky='ew',padx=4)
    button(main,stop,lambda m=b:run(m),red).grid(row=i+1,column=2,sticky='ew',padx=4)
button(main,'Остановить бота и закрыть отдельное окно Edge',lambda:run('all'),red).grid(row=3,column=0,columnspan=3,sticky='ew',pady=12,padx=4)
for i,(name,fn) in enumerate([('Обновить статус',lambda:run('check')),('Проверить проект',lambda:run('test')),('Инструкция',lambda:os.startfile(root/'Инструкция.txt'))]):
    button(main,name,fn,'#466262').grid(row=4,column=i,sticky='ew',padx=4)
info=label(main,'',10)
info.grid(row=5,column=0,columnspan=3,sticky='w',pady=(14,0))
label(main,'Обычную вкладку сайта закройте в браузере клавишами Ctrl+W.',9,'#4E6363').grid(row=6,column=0,columnspan=3,sticky='w')
if '--test' in sys.argv:
    app.withdraw()
    app.update_idletasks()
    assert len(buttons)==8
    app.destroy()
else:
    run('check')
    app.mainloop()

