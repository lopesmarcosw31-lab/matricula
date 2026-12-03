import os, json, smtplib, ssl, urllib.request
from email.message import EmailMessage

API = "https://yoyfptymvdylngofjtat.supabase.co/rest/v1/rpc/resumo_inscricoes"
CHAVE = os.environ["SUPABASE_ANON"]
ESTADO = "state/total.json"
DEST = ["lopesmarcosw31@gmail.com", "anne.carvalho.adm@gmail.com"]

req = urllib.request.Request(API, data=b"{}", headers={
    "apikey": CHAVE, "Authorization": "Bearer " + CHAVE, "Content-Type": "application/json"})
r = json.load(urllib.request.urlopen(req, timeout=30))
total = r[0]["total"] if isinstance(r, list) else r["total"]

try:
    antes = json.load(open(ESTADO))["total"]
except Exception:
    antes = 0   # primeira execução: conta tudo como novo

os.makedirs("state", exist_ok=True)
if total <= antes:
    json.dump({"total": total}, open(ESTADO, "w"))
    print("sem novidades", antes, total); raise SystemExit

novas = total - antes
m = EmailMessage()
m["Subject"] = f"Nova inscrição na ficha do Studio ({novas})"
m["From"] = os.environ["GMAIL_USER"]
m["To"] = ", ".join(DEST)
m.set_content(
    f"Chegou {novas} nova(s) inscrição(ões) pela ficha.\n\n"
    "Para ver os dados: Supabase > projeto studio-marcos-lopes > tabela inscricoes.\n"
    "https://supabase.com/dashboard/project/yoyfptymvdylngofjtat/editor\n\n"
    "Lembrete: nada é enviado ao aluno ou responsável sem o OK do Marcos.")
with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as s:
    s.login(os.environ["GMAIL_USER"], os.environ["GMAIL_APP_PASSWORD"].replace(" ", ""))
    s.send_message(m)
json.dump({"total": total}, open(ESTADO, "w"))   # só grava depois de enviar
print("aviso enviado", novas)
