# Pruebas automatizadas — CRUD de Clientes

Suite de pruebas E2E con **Selenium** (Python) sobre la aplicación
`crud-clientes` (PHP 8.2 + MySQL 8 + JavaScript vanilla), ejecutada con
**pytest** y **pytest-html**.

## Requisitos

- Python 3.10+ (probado con 3.14)
- [Geckodriver](https://github.com/mozilla/geckodriver) en el `PATH`
- Firefox instalado
- La aplicación bajo prueba corriendo (por defecto en
  `http://localhost:8080/public/index.html`)

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Puesta en marcha de la app

Desde el proyecto `crud-clientes` (Docker Compose):

```bash
docker compose up -d
```

Esto levanta `crud_app` (Apache+PHP en el puerto 8080) y `crud_db`
(MySQL 8, con `schema.sql` cargado en el primer arranque).

## Ejecución

```bash
# Headless (por defecto)
python -m pytest

# Con el navegador visible (para grabar el video)
python -m pytest --headed

# Solo un grupo de pruebas
python -m pytest -m crud
python -m pytest -m validacion
python -m pytest -m pagina

# App en otra URL
python -m pytest --app-url http://otra-maquina:8080/public/index.html

# Otro tiempo de espera por condición (segundos)
python -m pytest --timeout 30
```

Informe HTML:

```bash
python -m pytest --html=report.html --self-contained-html
```

## Estructura

```
selenium-crud-clientes/
├── conftest.py            # Fixtures: driver Firefox, página, datos únicos, CLI flags
├── pytest.ini             # Markers: pagina, crud, validacion
├── requirements.txt
├── pages/
│   └── clientes_page.py   # Page Object: localizadores e interacciones
├── tests/
│   ├── test_pagina.py       # P-00x carga, estructura y datos semilla (Read)
│   ├── test_crud.py         # C-00x / R-00x / U-00x / D-00x / F-00x operaciones CRUD
│   └── test_validaciones.py # V-00x validación local del formulario
└── docs/
    ├── informe.md           # Informe técnico de la suite
    └── guion-presentacion.md# Guion para la presentación en video
```

## Arquitectura

- **Page Object Model:** `pages/clientes_page.py` concentra todos los
  localizadores (ID, XPath, CSS) y las interacciones. Los tests solo usan
  métodos de alto nivel (`llenar_formulario`, `guardar`,
  `editar_por_nombre`, …) y ningún test conoce detalles de HTML.
- **Esperas explícitas:** `WebDriverWait` con expected conditions; el único
  wait implícito es de 2 s como red de seguridad.
- **Datos aislados:** cada prueba CRUD crea un cliente con sufijo aleatorio
  (`Auto <uuid8>`) y un fixture `autouse` lo elimina al terminar, pase o
  falle la prueba. Las pruebas no dependen del orden de ejecución.
- **Firefox + Geckodriver:** sin Chrome ni drivers binarios extra.

## Bots detectados por la suite

1. **Mensaje equivocado tras actualizar** (`app.js`): `resetForm()` se
   ejecutaba antes de elegir el texto del mensaje y dejaba `idEnEdicion =
   null`, por lo que al actualizar la app mostraba siempre «Cliente creado
   correctamente.». Corregido capturando el estado antes del reset.
2. **Charset de carga del schema**: el entrypoint de MySQL cargaba
   `schema.sql` con charset latin1, lo que dejó el nombre «María Fernández»
   doblemente codificado. Corregido añadiendo `SET NAMES utf8mb4;` al
   script de inicialización.
