import streamlit as st
import sqlite3, hashlib, os, json
from datetime import datetime
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
from PIL import Image

APP_DIR=os.path.dirname(os.path.abspath(__file__))
DB=os.path.join(APP_DIR,'civiclens.db')
UPLOADS=os.path.join(APP_DIR,'uploads'); os.makedirs(UPLOADS,exist_ok=True)

st.set_page_config(page_title='CivicLens | Smart City Intelligence',page_icon='🏙️',layout='wide',initial_sidebar_state='expanded')




st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #f8fafc !important;
    color: #1e293b !important;
}

/* Headings and text */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp p,
.stApp label,
.stApp span {
    color: #1e293b !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #eaf2ff !important;
}

/* Text inputs */
.stApp input,
.stApp textarea {
    background-color: #ffffff !important;
    color: #1e293b !important;
    -webkit-text-fill-color: #1e293b !important;
    border: 1px solid #cbd5e1 !important;
}

/* Select boxes */
.stApp div[data-baseweb="select"] {
    background-color: #ffffff !important;
    color: #1e293b !important;
}

/* Login/Register buttons */
.stApp div[data-testid="stFormSubmitButton"] button,
.stApp div[data-testid="stButton"] button {
    background-color: #2563eb !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

/* Button text */
.stApp button p,
.stApp button span {
    color: #ffffff !important;
}

/* Form cards */
.stApp div[data-testid="stForm"] {
    background-color: #ffffff !important;
    border: 1px solid #dbeafe !important;
    border-radius: 12px !important;
    padding: 20px !important;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: #ffffff !important;
    border: 1px solid #dbeafe !important;
    padding: 15px !important;
    border-radius: 10px !important;
}

</style>
""", unsafe_allow_html=True)




ISSUES=['Pothole','Garbage','Waterlogging','Streetlight','Road Damage','Open Drain','Other']
DEPT={'Pothole':'Roads & Transport','Garbage':'Sanitation','Waterlogging':'Water Works','Streetlight':'Electrical','Road Damage':'Roads & Transport','Open Drain':'Drainage','Other':'General Services'}
SEV={'Pothole':'High','Garbage':'Medium','Waterlogging':'High','Streetlight':'Medium','Road Damage':'High','Open Drain':'High','Other':'Low'}
STATUSES=['Pending','Assigned','In Progress','Resolved','Rejected']

def conn():
 c=sqlite3.connect(DB,check_same_thread=False); c.row_factory=sqlite3.Row; return c

def init_db():
 c=conn(); c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT,email TEXT UNIQUE,password TEXT,role TEXT DEFAULT 'citizen');
 CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,issue_type TEXT,description TEXT,location TEXT,lat REAL,lon REAL,image TEXT,severity TEXT,priority INTEGER,department TEXT,status TEXT DEFAULT 'Pending',created TEXT,user_id INTEGER,upvotes INTEGER DEFAULT 0);''')
 if not c.execute("SELECT id FROM users WHERE email='admin@civiclens.local'").fetchone(): c.execute('INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)',('CivicLens Admin','admin@civiclens.local',hashpw('admin123'),'admin'))
 if c.execute('SELECT COUNT(*) FROM reports').fetchone()[0]==0:
  sample=[('Dangerous pothole','Pothole','Large pothole near a busy junction.','Madhapur, Hyderabad',17.4483,78.3915,'High',92,'Roads & Transport','Pending'),('Garbage overflow','Garbage','Waste bin overflowing beside market.','Kondapur, Hyderabad',17.4650,78.3560,'Medium',66,'Sanitation','In Progress'),('Street light outage','Streetlight','Street lights are not working at night.','Gachibowli, Hyderabad',17.4401,78.3489,'Medium',58,'Electrical','Assigned'),('Waterlogging','Waterlogging','Water remains on road after rain.','Hitech City, Hyderabad',17.4504,78.3808,'High',88,'Water Works','Pending'),('Open drain','Open Drain','Drain cover is missing.','Jubilee Hills, Hyderabad',17.4300,78.4070,'High',81,'Drainage','Resolved')]
  for x in sample:c.execute('INSERT INTO reports(title,issue_type,description,location,lat,lon,severity,priority,department,status,created,user_id) VALUES(?,?,?,?,?,?,?,?,?,?,?,1)',(*x,datetime.now().strftime('%Y-%m-%d %H:%M')))
 c.commit();c.close()

def hashpw(p):return hashlib.sha256(p.encode()).hexdigest()
init_db()
if 'user' not in st.session_state:st.session_state.user=None

def get_reports():
 c=conn();df=pd.read_sql_query('SELECT r.*,u.name reporter FROM reports r LEFT JOIN users u ON r.user_id=u.id ORDER BY r.id DESC',c);c.close();return df

def login_ui():
 st.markdown('<div class="hero"><h1>🏙️ CivicLens</h1><p>AI-powered civic issue intelligence & smart city response</p></div>',unsafe_allow_html=True)
 a,b=st.columns(2)
 with a:
  with st.form('login'):
   st.subheader('Sign in');email=st.text_input('Email');password=st.text_input('Password',type='password');go=st.form_submit_button('Login',use_container_width=True)
   if go:
    c=conn();u=c.execute('SELECT * FROM users WHERE email=? AND password=?',(email.strip().lower(),hashpw(password))).fetchone();c.close()
    if u:st.session_state.user=dict(u);st.rerun()
    else:st.error('Incorrect email or password.')
 with b:
  with st.form('register'):
   st.subheader('Create citizen account');name=st.text_input('Full name');em=st.text_input('Email address');pw=st.text_input('Create password',type='password');reg=st.form_submit_button('Register',use_container_width=True)
   if reg:
    try:
     c=conn();c.execute('INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)',(name.strip(),em.strip().lower(),hashpw(pw),'citizen'));c.commit();c.close();st.success('Account created. Sign in now.')
    except:st.error('Email already registered or details invalid.')
 st.info('Demo admin: admin@civiclens.local / admin123')

if not st.session_state.user:
 login_ui();st.stop()
user=st.session_state.user
with st.sidebar:
 st.markdown('## 🏙️ CivicLens');st.caption('Urban Issue Intelligence')
 st.write(f"Signed in: **{user['name']}**");st.caption(user['role'].title())
 page=st.radio('Navigation',['Overview','Live Issue Map','Report an Issue','My Reports','Manage Reports','Analytics','About'],index=0)
 if st.button('Logout',use_container_width=True):st.session_state.user=None;st.rerun()
 st.markdown('---');st.caption('OpenStreetMap • Streamlit • SQLite')

df=get_reports();
st.markdown('<div class="hero"><h1>Smart City Civic Command Center</h1><p>Discover problems, map incidents, prioritize response, and track resolution.</p></div>',unsafe_allow_html=True)
if page=='Overview':
 c1,c2,c3,c4=st.columns(4)
 for col,label,val in zip([c1,c2,c3,c4],['Total reports','Open issues','High priority','Resolved'],[len(df),len(df[df.status!='Resolved']),len(df[df.severity=='High']),len(df[df.status=='Resolved'])]):col.metric(label,val)
 l,r=st.columns([1.4,1])
 with l:
  st.subheader('📍 City incident map');m=folium.Map(location=[17.44,78.38],zoom_start=12,tiles='CartoDB dark_matter')
  for _,x in df.dropna(subset=['lat','lon']).iterrows():
   color={'High':'red','Medium':'orange','Low':'green'}.get(x.severity,'blue');folium.CircleMarker([x.lat,x.lon],radius=8,color=color,fill=True,fill_opacity=.8,popup=f"#{x.id} {x.title} | {x.status}",tooltip=x.title).add_to(m)
  st_folium(m,height=420,use_container_width=True,key='overviewmap')
 with r:
  st.subheader('Priority distribution')
  if len(df):st.plotly_chart(px.pie(df,names='severity',hole=.5,color='severity',color_discrete_map={'High':'#ef4444','Medium':'#f59e0b','Low':'#22c55e'}),use_container_width=True)
  st.subheader('Recent reports');st.dataframe(df[['id','title','issue_type','severity','status']].head(7),hide_index=True,use_container_width=True)
elif page=='Live Issue Map':
 st.subheader('🗺️ Interactive incident map')
 f1,f2=st.columns(2);types=f1.multiselect('Issue type',ISSUES,default=ISSUES);levels=f2.multiselect('Severity',['High','Medium','Low'],default=['High','Medium','Low']);mapped=df[df.issue_type.isin(types)&df.severity.isin(levels)]
 center=[17.44,78.38]
 m=folium.Map(location=center,zoom_start=12,control_scale=True,tiles='OpenStreetMap')
 folium.TileLayer('CartoDB positron',name='Light map').add_to(m);folium.TileLayer('CartoDB dark_matter',name='Dark map').add_to(m)
 for _,x in mapped.dropna(subset=['lat','lon']).iterrows():
  color={'High':'red','Medium':'orange','Low':'green'}.get(x.severity,'blue');html=f"<b>{x.title}</b><br>Type: {x.issue_type}<br>Severity: {x.severity}<br>Priority: {x.priority}/100<br>Status: {x.status}<br>{x.location}"
  folium.Marker([x.lat,x.lon],tooltip=x.title,popup=folium.Popup(html,max_width=300),icon=folium.Icon(color=color,icon='exclamation-sign')).add_to(m)
 st_folium(m,height=600,use_container_width=True,key='live_map');st.caption(f'{len(mapped)} incidents shown • Map tiles require internet connection.')
 st.dataframe(mapped[['id','title','location','severity','priority','status']],hide_index=True,use_container_width=True)
elif page=='Report an Issue':
 st.subheader('📣 Report a civic issue');st.write('Pinpoint the issue on the map using coordinates or enter the location details below.')
 with st.form('reportform'):
  title=st.text_input('Short title');issue=st.selectbox('Issue category',ISSUES);desc=st.text_area('Description',placeholder='Explain what happened, how it affects people, and any safety concerns...');location=st.text_input('Location / landmark');co1,co2=st.columns(2);lat=co1.number_input('Latitude',value=17.4400,format='%.6f');lon=co2.number_input('Longitude',value=78.3800,format='%.6f');photo=st.file_uploader('Upload photo evidence',type=['png','jpg','jpeg','webp']);submit=st.form_submit_button('Submit report',use_container_width=True)
  if submit:
   if not title or not location or not desc:st.error('Please complete title, location and description.')
   else:
    img=''
    if photo:
     img=f'{datetime.now().strftime("%Y%m%d%H%M%S")}_{photo.name}';open(os.path.join(UPLOADS,img),'wb').write(photo.getbuffer())
    severity=SEV[issue];priority={'High':85,'Medium':60,'Low':35}[severity];priority=min(100,priority+min(len(desc)//20,15))
    c=conn();c.execute('INSERT INTO reports(title,issue_type,description,location,lat,lon,image,severity,priority,department,status,created,user_id) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',(title,issue,desc,location,lat,lon,img,severity,priority,DEPT[issue],'Pending',datetime.now().strftime('%Y-%m-%d %H:%M'),user['id']));c.commit();c.close();st.success('Report submitted successfully!');st.rerun()
 st.markdown('#### Location preview');preview=folium.Map(location=[17.44,78.38],zoom_start=12);folium.Marker([lat,lon] if 'lat' in locals() else [17.44,78.38],tooltip='Selected report location').add_to(preview);st_folium(preview,height=250,use_container_width=True,key='report_preview')
elif page=='My Reports':
 mine=df[df.user_id==user['id']];st.subheader('Your submitted reports');st.dataframe(mine[['id','title','issue_type','created','severity','status','priority']],hide_index=True,use_container_width=True)
 for _,x in mine.iterrows():
  with st.expander(f"#{x.id} • {x.title} • {x.status}"):
   st.write(x.description);st.write(f"📍 {x.location} | Department: {x.department} | Priority: {x.priority}/100")
   if x.image and os.path.exists(os.path.join(UPLOADS,x.image)):st.image(os.path.join(UPLOADS,x.image),width=350)
elif page=='Manage Reports':
 if user['role']!='admin':st.warning('Admin access required.');st.stop()
 st.subheader('🛠️ Civic operations desk');q=st.text_input('Search reports');view=df[df.title.str.contains(q,case=False,na=False)|df.location.str.contains(q,case=False,na=False)] if q else df
 for _,x in view.iterrows():
  with st.expander(f"#{x.id} {x.title} | {x.severity} | {x.status}"):
   st.write(x.description);st.write(f"{x.location} — {x.department}");new=st.selectbox('Update status',STATUSES,index=STATUSES.index(x.status),key=f'status{x.id}');priority=st.slider('Priority score',0,100,int(x.priority),key=f'prio{x.id}')
   if st.button('Save update',key=f'save{x.id}'):
    c=conn();c.execute('UPDATE reports SET status=?,priority=? WHERE id=?',(new,priority,int(x.id)));c.commit();c.close();st.success('Updated');st.rerun()
 st.download_button('Export all reports as CSV',df.to_csv(index=False).encode(),file_name='civiclens_reports.csv',mime='text/csv')
elif page=='Analytics':
 st.subheader('📊 Civic intelligence & trends');a,b=st.columns(2)
 with a:st.plotly_chart(px.bar(df.groupby('issue_type').size().reset_index(name='count'),x='issue_type',y='count',title='Issues by category'),use_container_width=True)
 with b:st.plotly_chart(px.histogram(df,x='status',color='severity',title='Workflow status by severity'),use_container_width=True)
 st.plotly_chart(px.scatter(df,x='priority',y='id',color='severity',size='priority',hover_name='title',title='Priority score vs incident'),use_container_width=True)
 if len(df):st.plotly_chart(px.line(df.groupby('created').size().reset_index(name='reports'),x='created',y='reports',title='Reports over time'),use_container_width=True)
 st.metric('Resolution rate',f"{(len(df[df.status=='Resolved'])/len(df)*100):.1f}%" if len(df) else '0%')
elif page=='About':
 st.subheader('CivicLens — AI Urban Problem Intelligence');st.write('A smart-city prototype for civic issue reporting, geospatial visualization, incident triage, status tracking and analytics.');st.markdown('**Included:** interactive Leaflet maps • severity and priority scoring demo • citizen accounts • admin workflow • photo evidence • SQLite persistence • CSV export • Plotly analytics.');st.warning('The current severity/priority logic is a transparent rule-based demo, not a trained AI model. Map tiles need internet. Demo data is seeded on first launch.')
 st.markdown('**Demo admin:** `admin@civiclens.local` / `admin123`')
