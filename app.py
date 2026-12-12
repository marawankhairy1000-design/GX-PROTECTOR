from flask import Flask, redirect, request, session, url_for, jsonify, render_template_string
import requests
import secrets
from pymongo import MongoClient
import time

app = Flask(__name__)
# مفتاح تشفير الجلسة (أي كلام عشوائي)
app.secret_key = "gx_protector_super_secret_key_123"

# ===================================================
# 🔥 هنا تحط المفاتيح بتاعتك (زي البوت بالظبط)
# ===================================================
CLIENT_ID = "1581001163732684854"
CLIENT_SECRET = "Jzj2mvidaC49E6MRLg_3h5u6E-ZWrsHl"
MONGO_URI = "mongodb+srv://ghanmig450_db_user:65RkflWRFsOmlT4h@cluster0.8fqlzdk.mongodb.net/"
# ⚠️ مهم جداً: غير الرابط ده لرابط موقعك على Vercel (بدون سلاش في الآخر)
REDIRECT_URI = "https://your-project-name.vercel.app/callback"
# ===================================================

# الاتصال بقاعدة البيانات
client = MongoClient(MONGO_URI)
db = client['gx_protector_db']
keys_collection = db['keys']

# ---------------------------------------------------------
# تصميم الواجهة (HTML + CSS)
# ---------------------------------------------------------
BASE_STYLE = """
<style>
    body { background-color: #0f0f13; color: #fff; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }
    .container { background: #1a1a24; padding: 40px; border-radius: 12px; box-shadow: 0 0 20px rgba(138, 43, 226, 0.2); text-align: center; width: 400px; border: 1px solid #333; }
    h1 { color: #a855f7; margin-bottom: 20px; letter-spacing: 2px; text-shadow: 0 0 10px rgba(168,85,247,0.5); }
    .btn { background: #5865F2; color: white; border: none; padding: 12px 24px; border-radius: 6px; cursor: pointer; font-size: 16px; text-decoration: none; display: inline-block; transition: 0.3s; width: 100%; box-sizing: border-box; margin-top: 10px; font-weight: bold; }
    .btn:hover { background: #4752c4; }
    .btn-green { background: #10b981; }
    .btn-green:hover { background: #059669; }
    .form-group { margin-bottom: 20px; text-align: left; }
    label { display: block; margin-bottom: 8px; color: #aaa; font-weight: bold; }
    input[type="file"] { background: #0f0f13; padding: 10px; border: 1px solid #333; color: white; border-radius: 6px; width: 100%; box-sizing: border-box; }
    .radio-group { display: flex; justify-content: space-around; margin-top: 10px; background: #0f0f13; padding: 10px; border-radius: 6px; border: 1px solid #333;}
    .radio-group label { display: flex; align-items: center; cursor: pointer; color: #fff; margin: 0; }
    .radio-group input { margin-right: 5px; accent-color: #a855f7; }
    .success-box { background: #1a1a24; border: 2px solid #10b981; padding: 20px; border-radius: 8px; margin-top: 20px; }
    .key { font-size: 20px; font-weight: bold; letter-spacing: 2px; margin: 15px 0; color: #10b981; background: #0f0f13; padding: 15px; border-radius: 6px; border: 1px dashed #10b981;}
    .note { font-size: 12px; color: #888; margin-top: 10px; }
</style>
"""

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    login_html = BASE_STYLE + """
    <div class="container">
        <h1>GX PROTECTOR</h1>
        <p style="color: #aaa; margin-bottom: 30px;">You must login to access the obfuscator.</p>
        <a href="/login" class="btn">Continue with Discord</a>
    </div>
    """
    return render_template_string(login_html)

@app.route('/login')
def login():
    discord_login_url = f"https://discord.com/api/oauth2/authorize?client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&response_type=code&scope=identify"
    return redirect(discord_login_url)

@app.route('/callback')
def callback():
    code = request.args.get('code')
    if not code:
        return "Error: No code provided", 400

    data = {
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': REDIRECT_URI
    }
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    response = requests.post('https://discord.com/api/oauth2/token', data=data, headers=headers)
    tokens = response.json()

    if 'access_token' not in tokens:
        return f"Error: Failed to get access token. {tokens}", 400

    headers = {'Authorization': f"Bearer {tokens['access_token']}"}
    user_response = requests.get('https://discord.com/api/users/@me', headers=headers)
    user_data = user_response.json()
    
    session['user_id'] = user_data['id']
    session['username'] = user_data['username']

    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('home'))
        
    dashboard_html = BASE_STYLE + f"""
    <div class="container">
        <h1>GX PROTECTOR</h1>
        <p style="color: #aaa;">Logged in as: <b>{session['username']}</b></p>
        <hr style="border-color: #333; margin: 20px 0;">
        
        <form action="/generate" method="POST" enctype="multipart/form-data">
            <div class="form-group">
                <label>UPLOAD FILE (.txt, .lua)</label>
                <input type="file" name="script_file" accept=".txt,.lua" required>
            </div>
            
            <div class="form-group">
                <label>CHOOSE OBF</label>
                <div class="radio-group">
                    <label><input type="radio" name="version" value="v1.1" checked> v1.1</label>
                    <label><input type="radio" name="version" value="v1.2"> v1.2</label>
                    <label><input type="radio" name="version" value="v1.3"> v1.3</label>
                </div>
            </div>
            
            <button type="submit" class="btn btn-green">GET YOUR LINK</button>
        </form>
    </div>
    """
    return render_template_string(dashboard_html)

@app.route('/generate', methods=['POST'])
def generate():
    if 'user_id' not in session:
        return redirect(url_for('home'))
        
    file = request.files.get('script_file')
    version = request.form.get('version')
    user_id = session['user_id']
    
    if not file:
        return "No file uploaded", 400
        
    # 🔥 توليد المفتاح (اللينك)
    new_key = f"WEB-{secrets.token_hex(4).upper()}"
    
    # حفظ المفتاح في الداتابيز
    keys_collection.delete_many({"user_id": user_id}) 
    keys_collection.insert_one({
        "user_id": user_id,
        "key": new_key,
        "version": version,
        "filename": file.filename,
        "used": False,
        "created_at": time.time()
    })

    success_html = BASE_STYLE + f"""
    <div class="container">
        <h1>SUCCESS!</h1>
        <div class="success-box">
            <p>File <b>{file.filename}</b> has been queued for obfuscation using <b>{version}</b>.</p>
            <p>Here is your key:</p>
            <div class="key">{new_key}</div>
            <p class="note">Copy this key and use <b>/link {new_key}</b> in our Discord server to get your role.</p>
        </div>
        <a href="/dashboard" class="btn" style="margin-top: 20px;">Back to Dashboard</a>
    </div>
    """
    return render_template_string(success_html)

# 🔥 الرابط اللي البوت هيسأله عشان يتأكد من المفتاح
@app.route('/api/verify')
def verify():
    key = request.args.get('key')
    user_id = request.args.get('user_id')
    
    record = keys_collection.find_one({"key": key})
    
    if record and str(record['user_id']) == str(user_id) and not record.get('used'):
        keys_collection.update_one({"key": key}, {"$set": {"used": True}})
        return jsonify({"valid": True})
        
    return jsonify({"valid": False})

if __name__ == '__main__':
    app.run(port=5000)
