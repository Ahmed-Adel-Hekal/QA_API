from flask import Flask 
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

db = SQLAlchemy()
jwt = JWTManager()


def create_app():

    app = Flask(__name__)

    app.config['JWT_SECRET_KEY'] =  'secret-code'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
    
    from backend.routes.auth import auth
    from backend.routes.upload import upload_bp
    from backend.routes.ask import ask_bp


    db.init_app(app)
    jwt.init_app(app)
    app.register_blueprint(auth)
    app.register_blueprint(upload_bp)
    app.register_blueprint(ask_bp)


    @app.route('/')
    def index():
        return {'status': 'API is working'}
    
    return app