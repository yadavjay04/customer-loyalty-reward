import sqlite3,os
from functools import wraps
from flask import Flask,render_template,request,redirect,session,flash
from werkzeug.security import generate_password_hash,check_password_hash
app=Flask(__name__); app.secret_key=os.environ.get('SECRET_KEY','dev-secret-change-me'); DB='loyalty.db'
def conn():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init():
 with conn() as c:
  c.execute('CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY,name TEXT,email TEXT UNIQUE,password TEXT,points INTEGER DEFAULT 0)')
  c.execute('CREATE TABLE IF NOT EXISTS codes(id INTEGER PRIMARY KEY,code TEXT UNIQUE,points INTEGER,customer INTEGER,used_at TEXT)')
  c.execute('CREATE TABLE IF NOT EXISTS rewards(id INTEGER PRIMARY KEY,title TEXT,cost INTEGER,description TEXT)')
  if c.execute('SELECT COUNT(*) FROM codes').fetchone()[0]==0: c.executemany('INSERT INTO codes(code,points) VALUES(?,10)',[(f'BOX-{i:04}',) for i in range(1,31)])
  if c.execute('SELECT COUNT(*) FROM rewards').fetchone()[0]==0:c.executemany('INSERT INTO rewards(title,cost,description) VALUES(?,?,?)',[('Small Gift',50,'A small thank-you gift.'),('Factory Discount',100,'Discount for a future purchase.'),('Premium Gift',200,'A premium demo reward.')])
def auth(f):
 @wraps(f)
 def w(*a,**k):
  if not session.get('uid'):return redirect('/login')
  return f(*a,**k)
 return w
def admin(f):
 @wraps(f)
 def w(*a,**k):
  if not session.get('admin'):return redirect('/admin')
  return f(*a,**k)
 return w
@app.route('/')
def home():return render_template('home.html')
@app.route('/register',methods=['GET','POST'])
def register():
 if request.method=='POST':
  try:
   with conn() as c:c.execute('INSERT INTO customers(name,email,password) VALUES(?,?,?)',(request.form['name'].strip(),request.form['email'].lower(),generate_password_hash(request.form['password']))); c.commit()
   flash('Account created. Please log in.','success');return redirect('/login')
  except sqlite3.IntegrityError:flash('Email is already registered.','error')
 return render_template('register.html')
@app.route('/login',methods=['GET','POST'])
def login():
 if request.method=='POST':
  with conn() as c:u=c.execute('SELECT * FROM customers WHERE email=?',(request.form['email'].lower(),)).fetchone()
  if u and check_password_hash(u['password'],request.form['password']):session['uid']=u['id'];session['name']=u['name'];return redirect('/dashboard')
  flash('Invalid email or password.','error')
 return render_template('login.html')
@app.route('/logout')
def logout():session.clear();return redirect('/')
@app.route('/dashboard')
@auth
def dashboard():
 with conn() as c:u=c.execute('SELECT * FROM customers WHERE id=?',(session['uid'],)).fetchone(); r=c.execute('SELECT * FROM rewards ORDER BY cost').fetchall(); h=c.execute('SELECT code,points,used_at FROM codes WHERE customer=? ORDER BY used_at DESC',(u['id'],)).fetchall()
 return render_template('dashboard.html',u=u,rewards=r,history=h)
@app.route('/redeem',methods=['POST'])
@auth
def redeem():
 code=request.form['code'].strip().upper()
 with conn() as c:
  r=c.execute('SELECT * FROM codes WHERE code=?',(code,)).fetchone()
  if not r:flash('Code not found.','error')
  elif r['customer'] is not None:flash('Code already used.','error')
  else:
   result=c.execute("UPDATE codes SET customer=?,used_at=datetime('now') WHERE id=? AND customer IS NULL",(session['uid'],r['id']))
   if result.rowcount:c.execute('UPDATE customers SET points=points+? WHERE id=?',(r['points'],session['uid']));c.commit();flash(f"Added {r['points']} points!",'success')
   else:flash('Code was just used by another customer.','error')
 return redirect('/dashboard')
@app.route('/claim/<int:rid>',methods=['POST'])
@auth
def claim(rid):
 with conn() as c:u=c.execute('SELECT points FROM customers WHERE id=?',(session['uid'],)).fetchone();r=c.execute('SELECT * FROM rewards WHERE id=?',(rid,)).fetchone()
 if r and u['points']>=r['cost']:
  with conn() as c:c.execute('UPDATE customers SET points=points-? WHERE id=?',(r['cost'],session['uid']));c.commit()
  flash('Reward claimed (demo only).','success')
 else:flash('Not enough points or reward unavailable.','error')
 return redirect('/dashboard')
@app.route('/admin',methods=['GET','POST'])
def admin_login():
 if request.method=='POST':
  if request.form['username']==os.environ.get('ADMIN_USERNAME','admin') and request.form['password']==os.environ.get('ADMIN_PASSWORD','admin123'):session['admin']=True;return redirect('/admin/dashboard')
  flash('Admin login failed.','error')
 return render_template('admin_login.html')
@app.route('/admin/dashboard')
@admin
def admin_dash():
 with conn() as c:users=c.execute('SELECT name,email,points FROM customers ORDER BY points DESC').fetchall();codes=c.execute('SELECT codes.*,customers.name AS customer_name FROM codes LEFT JOIN customers ON customers.id=codes.customer ORDER BY codes.id').fetchall(); stats=[c.execute('SELECT COUNT(*) FROM customers').fetchone()[0],c.execute('SELECT COUNT(*) FROM codes WHERE customer IS NOT NULL').fetchone()[0],c.execute('SELECT COUNT(*) FROM codes WHERE customer IS NULL').fetchone()[0],c.execute('SELECT COALESCE(SUM(points),0) FROM customers').fetchone()[0]]
 return render_template('admin_dash.html',users=users,codes=codes,stats=stats)
@app.route('/admin/logout')
def admin_logout():session.pop('admin',None);return redirect('/')
if __name__=='__main__':init();app.run(debug=True)
