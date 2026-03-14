import os 
from sqlalchemy import create_engine


class Config(object):
    SECRET_KEY = "ClaveSecreta"
    SESSION_COOKIE_SECURE = False
    

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:root@localhost:3306/examePizzas'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'llave_secreta'
