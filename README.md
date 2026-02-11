
# Arabe Food – Blog Profesional (con Panel Admin)

Este proyecto es un blog dinámico construido con **Flask + SQLite**, con **panel de administración** para crear/editar artículos, subir imágenes y publicarlos. 

- **Admin (email fijo):** `monir.b@outlook.com`
- **Contraseña:** la defines tú mismo con el script `init_admin.py`

## 1) Requisitos
- Python 3.10+
- pip

## 2) Instalar dependencias
```bash
pip install -r requirements.txt
```

## 3) Inicializar base de datos
```bash
flask --app app.py init-db
```

## 4) Crear/actualizar ADMIN y establecer tu contraseña
> Por seguridad, **la contraseña la introduces tú**. Nadie más la conocerá.
```bash
python init_admin.py
```

## 5) Ejecutar el servidor en local
```bash
flask --app app.py run
```

Abre: http://127.0.0.1:5000

## 6) Acceder al panel admin
- URL: `http://127.0.0.1:5000/admin`
- Email: `monir.b@outlook.com`
- Contraseña: (la que pusiste en `init_admin.py`)

## 7) Crear artículos
Desde el panel: **Nuevo artículo** → título, contenido (HTML permitido), imagen de portada (opcional), y publicar.

## 8) Subida de imágenes
Las imágenes se guardan en `static/uploads`. Este directorio ya está creado.

## 9) Despliegue (opcional)
Puedes publicar en cualquier hosting con soporte Python (u usar un contenedor Docker si lo prefieres). Para dominios, te recomiendo IONOS/Hostinger.

## 10) Seguridad
- Cambia `SECRET_KEY` (variable de entorno `SECRET_KEY`)
- Guarda una copia de `site.db`
- Usa HTTPS en producción

---
© 2026 Arabe Food
