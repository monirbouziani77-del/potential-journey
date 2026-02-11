
import getpass
from app import db, User, ADMIN_EMAIL, app
from werkzeug.security import generate_password_hash

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        email = ADMIN_EMAIL
        print(f'Creando/actualizando ADMIN para: {email}')
        password = getpass.getpass('Introduce la nueva contraseña (no se mostrará): ')
        if len(password) < 6:
            print('La contraseña debe tener al menos 6 caracteres.')
            raise SystemExit(1)
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(email=email, password_hash=generate_password_hash(password))
            db.session.add(user)
        else:
            user.password_hash = generate_password_hash(password)
        db.session.commit()
        print('ADMIN configurado correctamente.')
