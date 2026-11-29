"""مسح اسم مسيء من «بصمة وطن» (alam/g/$uid/n) بحساب الخدمة. البصمة نفسها ورقمها يبقون.
الاستخدام: UIDS="uid1 uid2" python3 _tools/alam/mod.py"""
import os,json,requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request
DB='https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app'
cr=service_account.Credentials.from_service_account_info(json.loads(os.environ['FIREBASE_SA']),scopes=['https://www.googleapis.com/auth/firebase.database','https://www.googleapis.com/auth/userinfo.email'])
cr.refresh(Request());tok=cr.token
for u in os.environ.get('UIDS','').split():
    r=requests.get(f'{DB}/alam/g/{u}/n.json',params={'access_token':tok});print(u,'قبل:',r.text)
    r=requests.delete(f'{DB}/alam/g/{u}/n.json',params={'access_token':tok});print(u,'مسح:',r.status_code)
