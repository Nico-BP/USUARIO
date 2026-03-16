from flask import Flask
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = 'iumafis_secret_key_2024'

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'sistema_asistencias_iumafis'

mysql = MySQL(app)