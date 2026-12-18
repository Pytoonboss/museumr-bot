from pathlib import Path
import os,subprocess
root=Path(__file__).resolve().parent
pref=root/'browser.txt'
choices={}
for name,sub in [('Яндекс Браузер','Yandex/YandexBrowser/Application/browser.exe'),('Google Chrome','Google/Chrome/Application/chrome.exe'),('Mozilla Firefox','Mozilla Firefox/firefox.exe'),('Microsoft Edge','Microsoft/Edge/Application/msedge.exe')]:
    for directory in [Path(os.environ['ProgramFiles']),Path(os.environ['ProgramFiles(x86)']),Path.home()/'AppData/Local']:
        if (directory/sub).is_file():
            choices[name]=directory/sub
            break
choices['По умолчанию в Windows']=None
managed='Edge — отдельное окно'
if 'Microsoft Edge' in choices:choices[managed]=choices['Microsoft Edge']
def selected():
    value=pref.read_text(encoding='utf8').strip() if pref.exists() else ''
    return value if value in choices else next(iter(choices))
def launch():
    name=selected()
    site=root/'index.html'
    if not site.is_file():raise FileNotFoundError(site)
    exe=choices[name]
    if exe is None:os.startfile(site)
    elif name==managed:
        profile=Path.home()/'AppData/Local/MuseumrBot/Site'
        subprocess.Popen([str(exe),'--user-data-dir='+str(profile),'--no-first-run','--no-default-browser-check','--app='+site.as_uri()])
    else:
        subprocess.Popen([str(exe),site.as_uri()])
