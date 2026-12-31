import sys, os, time
def record(message):
 with open(os.path.join(os.path.dirname(__file__),'startup.log'),'a',encoding='utf8') as log:
  print(time.strftime('%Y-%m-%d %H:%M:%S'), os.getpid(), message,file=log)
def report(tp,ex,tb):
 import traceback,ctypes
 msg=''.join(traceback.format_exception(tp,ex,tb))
 record(msg)
 ctypes.windll.user32.MessageBoxW(None,str(ex)[:350],'皎月连串流助手启动失败',16)
sys.excepthook=report
record('start')
import os, time, json, http.client, ipaddress, ctypes, threading, sys
from pathlib import Path
import psutil, yaml, tkinter as tk
from tkinter import ttk
base=Path(__file__).resolve().parent
cfg=Path(os.environ['APPDATA'])/'io.github.clash-verge-rev.clash-verge-rev'/'clash-verge.yaml'
exe=Path(r'D:\natpierce-win-v1.06\natpierce.exe')
event=threading.Event()
title='皎月连串流助手'
status='正在检查 Clash 和皎月连'
secret=None
def api(path,body=None):
 global secret
 if secret is None:
  secret=str(yaml.safe_load(cfg.read_text(encoding='utf8')).get('secret',''))
 root='\\\\.\\pipe\\'
 pipes=[root+n for n in os.listdir(root) if n.startswith('verge-mihomo-production-')]
 if len(pipes)!=1: raise RuntimeError('pipe')
 with open(pipes[0],'r+b',buffering=0) as f:
  class Pipe:
   def makefile(self,*a):return __import__("io").BufferedReader(f)
  data=json.dumps(body).encode() if body else b''
  f.write((('PATCH' if body else 'GET')+' /'+path+' HTTP/1.1\r\nHost: localhost\r\nAuthorization: Bearer '+secret+'\r\nConnection: close\r\nContent-Type: application/json\r\nContent-Length: '+str(len(data))+'\r\n\r\n').encode()+data)
  r=http.client.HTTPResponse(Pipe());r.begin();raw=r.read()
  if r.status not in (200,204):
   secret=None
   raise RuntimeError('api')
  return json.loads(raw) if raw else {}
def candidate(m):
 if m.get('network')!='udp' or Path(m.get('processPath') or '')!=exe or m.get('host'):return None
 try:
  a=ipaddress.IPv6Address(m['destinationIP'])
  if a in ipaddress.IPv6Network('2000::/3') and a.is_global and int(m['destinationPort'])>=1024:return str(a)+'/128'
 except (ValueError,KeyError):pass
owned={}
previous=None
def update(add,remove):
 t=api('configs')['tun']
 old=t.get('route-exclude-address') or []
 if not t['enable'] or not t['auto-route']:return
 new=[a for a in old if a not in remove]+sorted(add-set(old))
 if new!=old:
  t['route-exclude-address']=new
  api('configs',{'tun':t})
  for a in set(new)-set(old):owned[a]=time.monotonic()
  if set(api('configs')['tun']['route-exclude-address'])!=set(new):raise RuntimeError('verify')
 for a in remove:owned.pop(a,None)
def cleanup():
 global previous
 if owned:update(set(),set(owned))
 if previous is not None and api('configs')['find-process-mode']=='always':
  api('configs',{'find-process-mode':previous})
 previous=None
def run():
 global previous,status
 last=0
 seen=set()
 received=None
 while not event.is_set():
  try:
   now=time.monotonic()
   if now-last>=2:
    last=now
    active=any(p.info['name']=='natpierce.exe' for p in psutil.process_iter(['name']))
    if not active:
     cleanup();status='等待皎月连启动';last=0;event.wait(3);continue
    conf=api('configs');t=conf['tun']
    if not t['enable'] or not t['auto-route']:
     status='TUN 未开启，暂停监测';last=0;event.wait(3);continue
    for a in list(owned):
     if a not in t.get('route-exclude-address',[]):owned.pop(a)
    if conf['find-process-mode']!='always':
     previous=conf['find-process-mode'];api('configs',{'find-process-mode':'always'})
    counters=psutil.net_io_counters(pernic=True).get('natpierce')
    count=counters.bytes_recv if counters else 0
    if received is not None and count>received:
     for a in owned:owned[a]=now
    received=count
    expired={a for a,v in owned.items() if now-v>300}
    if expired:update(set(),expired)
   clients=api('connections').get('connections') or []
   ids={x['id'] for x in clients}
   add={candidate(x['metadata']) for x in clients if x['id'] not in seen}-{None}-set(owned)
   if add:
    until=time.monotonic()+.18
    while time.monotonic()<until:
     time.sleep(.09)
     add.update(candidate(x['metadata']) for x in api('connections').get('connections') or [])
    add-={None}|set(owned)
    if len(add)+len(owned)<=8:update(add,set())
   seen=ids
   status='正在监测皎月连    ·    临时 IPv6 路由 '+str(len(owned))+' 条'
   event.wait(.18 if not owned else .4)
  except Exception as e:
   status='等待 Clash 恢复连接  '+type(e).__name__;last=0;event.wait(3)
 try:cleanup()
 except Exception:status='清理未完成，请重新加载 Clash 配置'
 else:status='已停止'
if __name__=='__main__':
 u=ctypes.windll.user32
 # A closing instance keeps the mutex while it restores the network settings.
 # Wait for it to finish instead of sending focus to a disappearing window.
 from ctypes import wintypes as w
 k=ctypes.WinDLL('kernel32',use_last_error=True)
 k.CreateMutexW.argtypes=[w.LPVOID,w.BOOL,w.LPCWSTR]
 k.CreateMutexW.restype=w.HANDLE
 k.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD]
 u.FindWindowW.argtypes=[w.LPCWSTR,w.LPCWSTR]
 u.FindWindowW.restype=w.HWND
 u.ShowWindow.argtypes=[w.HWND,ctypes.c_int]
 u.SetForegroundWindow.argtypes=[w.HWND]
 mutex=k.CreateMutexW(None,True,'Local\\CouperNatpierceHelper')
 if not mutex:
  u.MessageBoxW(None,'无法创建启动锁，请稍后再试。',title,16)
  sys.exit(1)
 if ctypes.get_last_error()==183:
  # The first release used an unowned mutex. Reuse its window too.
  h=u.FindWindowW(None,title)
  if h:
   u.ShowWindow(h,9)
   u.SetForegroundWindow(h)
   sys.exit()
  for _ in range(80):
   result=k.WaitForSingleObject(mutex,100)
   if result in (0,128):break
   h=u.FindWindowW(None,title)
   if h:
    u.ShowWindow(h,9)
    u.SetForegroundWindow(h)
    sys.exit()
  else:
   u.MessageBoxW(None,'上一个助手仍在启动或清理路由，请稍后重试。',title,48)
   sys.exit(1)
 ctypes.windll.shcore.SetProcessDpiAwareness(1)
 app=tk.Tk();app.title(title);app.resizable(False,False)
 box=ttk.Frame(app,padding=24);box.pack()
 ttk.Label(box,text='皎月连  ·  Clash TUN',font=('Microsoft YaHei UI',14,'bold')).pack(anchor='w')
 line=ttk.Label(box,width=48,font=('Microsoft YaHei UI',10));line.pack(anchor='w',pady=15)
 ttk.Label(box,text='串流时请保持助手运行，可最小化。\n如首次连接超时，请等几秒再连一次。\n关闭助手会撤销临时路由，可能中断串流。').pack(anchor='w')
 def stop():
  app.title(title+' - 正在退出')
  event.set();line.configure(text='正在清理临时路由…')
 ttk.Button(box,text='停止并退出',command=stop).pack(anchor='e',pady=(15,0))
 app.protocol('WM_DELETE_WINDOW',stop)
 worker=threading.Thread(target=run,daemon=True);worker.start()
 def tick():
  if not worker.is_alive() and status=='已停止':app.destroy();return
  if not worker.is_alive():app.title(title);app.protocol('WM_DELETE_WINDOW',app.destroy)
  if not event.is_set() or not worker.is_alive():line.configure(text=status)
  app.after(500,tick)
 tick()
 if '--min' in sys.argv:app.iconify()
 record('window '+app.state())
 app.after(150,lambda: (app.lift(),app.focus_force()) if '--min' not in sys.argv else None)
 app.mainloop()
 record('closed')




