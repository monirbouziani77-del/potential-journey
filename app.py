
import os
import secrets
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, current_user, login_required, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# --------- Config ---------
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'site.db')
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png','jpg','jpeg','gif','webp'}

ADMIN_EMAIL = 'monir.b@outlook.com'  # Solo este correo puede administrar

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change-this-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'admin_login'

# --------- Modelos ---------
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default='admin')

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(220), unique=True, nullable=False)
    content = db.Column(db.Text, nullable=False)
    cover_image = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    published = db.Column(db.Boolean, default=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --------- Helpers ---------
from unicodedata import normalize

def slugify(text):
    text = normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')
    text = ''.join(c if c.isalnum() else '-' for c in text)
    text = '-'.join([p for p in text.split('-') if p])
    return text.lower()[:220]

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --------- Rutas públicas ---------
@app.route('/')
def index():
    posts = Post.query.filter_by(published=True).order_by(Post.created_at.desc()).limit(12).all()
    return render_template('index.html', posts=posts)

@app.route('/post/<slug>')
def post_detail(slug):
    post = Post.query.filter_by(slug=slug, published=True).first_or_404()
    return render_template('post_detail.html', post=post)

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# --------- Auth admin ---------
@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email','').strip().lower()
        password = request.form.get('password','')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password) and user.email == ADMIN_EMAIL:
            login_user(user)
            flash('Has iniciado sesión', 'success')
            return redirect(url_for('admin_dashboard'))
        flash('Credenciales inválidas o no tienes permisos de admin', 'danger')
    return render_template('admin_login.html')

@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    flash('Sesión cerrada', 'info')
    return redirect(url_for('admin_login'))

# --------- Panel Admin ---------
@app.route('/admin')
@login_required
def admin_dashboard():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('admin_dashboard.html', posts=posts)

@app.route('/admin/post/new', methods=['GET','POST'])
@login_required
def admin_post_new():
    if request.method == 'POST':
        title = request.form.get('title','').strip()
        content = request.form.get('content','').strip()
        published = True if request.form.get('published')=='on' else False
        slug = slugify(title)
        cover_path = None
        file = request.files.get('cover')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            rand = secrets.token_hex(4)
            filename = f"{rand}_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            cover_path = f"/uploads/{filename}"
        if not title or not content:
            flash('Título y contenido son obligatorios', 'warning')
            return render_template('admin_edit_post.html')
        if Post.query.filter_by(slug=slug).first():
            slug = f"{slug}-{secrets.token_hex(3)}"
        post = Post(title=title, slug=slug, content=content, cover_image=cover_path, published=published)
        db.session.add(post)
        db.session.commit()
        flash('Artículo creado', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('admin_edit_post.html')

@app.route('/admin/post/<int:post_id>/edit', methods=['GET','POST'])
@login_required
def admin_post_edit(post_id):
    post = Post.query.get_or_404(post_id)
    if request.method == 'POST':
        post.title = request.form.get('title','').strip()
        post.content = request.form.get('content','').strip()
        post.published = True if request.form.get('published')=='on' else False
        new_slug = slugify(post.title)
        if new_slug and new_slug != post.slug and not Post.query.filter_by(slug=new_slug).first():
            post.slug = new_slug
        file = request.files.get('cover')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            rand = secrets.token_hex(4)
            filename = f"{rand}_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            post.cover_image = f"/uploads/{filename}"
        db.session.commit()
        flash('Artículo actualizado', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('admin_edit_post.html', post=post)

@app.route('/admin/post/<int:post_id>/delete', methods=['POST'])
@login_required
def admin_post_delete(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('Artículo eliminado', 'info')
    return redirect(url_for('admin_dashboard'))

# --------- CLI para inicializar DB ---------
@app.cli.command('init-db')
def init_db():
    """Inicializa la base de datos."""
    db.create_all()
    print('Base de datos creada en', DB_PATH)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
