"""Uji integrasi mandiri. Jalankan sesudah RabbitMQ siap."""
import os
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path
import requests

root = Path(__file__).resolve().parent
tmp = tempfile.TemporaryDirectory()
os.environ["HOP_DB"] = str(Path(tmp.name)/"test.db")
os.environ["HOP_PREFIX"] = "test_"+uuid.uuid4().hex[:8]
import core

url = "http://127.0.0.1:8000/api"
processes = []
logs = []


def start(role):
    log = open(root/(role+".log"),"w",encoding="utf8")
    logs.append(log)
    processes.append(subprocess.Popen([sys.executable, str(root/"app.py"), role],
                                      stdout=log, stderr=subprocess.STDOUT))


def state():
    return requests.get(url, timeout=4).json()


def wait(check):
    for _ in range(100):
        assert all(p.poll() is None for p in processes), "Periksa log dan port 8000"
        try:
            if check():
                return
        except requests.ConnectionError:
            pass
        time.sleep(.1)
    raise TimeoutError("Periksa log worker")


def submit(n, book):
    response = requests.post(url,data={"npm":"26063100"+str(n),"book":"B0"+str(book)},timeout=8)
    assert response.status_code == 202
    return response.json()


def depth(role):
    with core.broker() as ch:
        return ch.queue_declare(core.PREFIX+"."+role,passive=True).method.message_count


try:
    import socket
    with socket.socket() as s:
        s.bind(("127.0.0.1",8000))
    start("web")
    wait(lambda: state()["loans"] == [])
    assert requests.post(url,data={"npm":"abc","book":"B01"},timeout=3).status_code == 400
    print("PASS 01 | NPM salah format -> HTTP 400")
    if os.getenv("HOP_CAPTURE"):
        from playwright.sync_api import sync_playwright
        screens = Path('artifacts')
        screens.mkdir(exist_ok=True)
        pw=sync_playwright().start()
        browser=pw.chromium.launch(channel="msedge")
        page=browser.new_page(viewport={"width":1200,"height":840})
        page.goto(url[:-3])
        page.wait_for_selector(".online")
        page.screenshot(path=screens / "HopLib.png",full_page=True)
        page.set_viewport_size({"width":390,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=screens / "Mobile.png",full_page=True)
        page.fill('input[name=npm]', '260631001')
        page.get_by_role("combobox").click()
        page.get_by_role("option",name="Sistem Terdistribusi",exact=False).first.click()
        with page.expect_response(lambda r:r.request.method=="POST") as event:
            page.click("form button[type=submit]")
        assert event.value.status==202
        first=event.value.json()
        page.set_viewport_size({"width":1200,"height":840})
        page.wait_for_selector(".Menunggu")
        page.screenshot(path=screens / "waiting.png",full_page=True)
    else:
        first=submit(1,1)
    assert depth("validate")==1 and state()["loans"][0]["status"]=="Menunggu"
    print("PASS 02 | HTTP 202 | validate ready=1 | Menunggu")
    start("validate")
    wait(lambda: depth("notify")==1)
    row = state()["loans"][0]
    assert row["status"]=="Disetujui" and row["notified"] is None
    print("PASS 03 | notify ready=1 | Disetujui | notified=NULL")
    start("notify")
    wait(lambda: state()["loans"][0]["notified"])
    stamp=state()["loans"][0]["notified"]
    print("PASS 04 | Notifikasi tersimpan",stamp,"UTC")
    with core.broker() as ch:
        core.publish(ch,"validate",first)
    for i,(n,b,reason) in enumerate([
        (1,1,"Buku sedang Anda pinjam"),(3,2,"Keanggotaan tidak aktif"),
        (9,1,"Anggota tidak terdaftar"),(2,4,"Stok habis"),
        (1,2,"Buku siap dibaca"),(1,3,"Batas dua pinjaman tercapai"),
        (2,3,"Buku siap dibaca")],5):
        item=submit(n,b)
        wait(lambda: state()["loans"][0]["notified"])
        row=state()["loans"][0]
        assert row["id"]==item["id"] and row["reason"]==reason
        assert row["status"]==("Disetujui" if reason=="Buku siap dibaca" else "Ditolak")
        print(f"PASS {i:02} | {item['npm']} | B0{b} | {reason}")
    result=state()
    assert len(result["loans"])==8 and result["loans"][-1]["notified"]==stamp
    assert [v[1] for v in result["books"].values()]==[2,1,0,0]
    assert depth("notify")==depth("validate")==0
    assert (root/"notify.log").read_text().count(first["id"])==2
    print("PASS 12 | ID ulang | 8 baris | stok 2,1,0,0 | ready=0,0")
    if os.getenv("HOP_CAPTURE"):
        page.reload()
        page.wait_for_selector(".Ditolak")
        page.screenshot(path=screens / "result.png",full_page=True)
        page.get_by_role("button",name="Ditolak").click()
        assert page.locator("article").count()==5
        browser.close()
        pw.stop()
finally:
    for p in processes:
        p.terminate()
        p.wait()
    for log in logs:
        log.close()
    if processes:
        with core.broker() as ch:
            for role in ("validate","notify"):
                ch.queue_delete(core.PREFIX+"."+role)
    tmp.cleanup()
