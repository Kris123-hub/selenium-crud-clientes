# Informe técnico — Pruebas Selenium sobre CRUD de Clientes

## 1. Objetivo

Verificar de extremo a extremo la aplicación `crud-clientes`: acceso
protegido (login, sesión y cierre), carga y estructura de la página de
Clientes, las cuatro operaciones CRUD, la validación local del formulario,
los valores límite de cada campo y la integridad de los datos semilla.

## 2. Entorno

| Componente        | Detalle                                        |
|-------------------|------------------------------------------------|
| App bajo prueba   | PHP 8.2 + Apache + MySQL 8 + JS vanilla (Docker) |
| URL               | `http://localhost:8080/public/` (login en `login.php`, app en `index.php`) |
| Lenguaje de prueba| Python 3.14                                    |
| Framework         | Selenium 4.54 + pytest 9.2 + pytest-html 4.2   |
| Navegador         | Firefox 152 (headless por defecto) + Geckodriver |
| Arquitectura      | Page Object Model                              |

## 3. Estructura de la suite

```
conftest.py             fixtures, flags de línea de comandos, capturas automáticas
pytest.ini              markers: pagina, crud, validacion, login, limites
pages/login_page.py     Page Object del login
pages/clientes_page.py  Page Object (localizadores + interacciones)
tests/test_login.py     6 pruebas (L-01…L-06)
tests/test_limites.py   6 pruebas (B-01…B-06)
tests/test_pagina.py    5 pruebas (P-001…P-005, P-004 parametrizada ×3)
tests/test_crud.py      8 pruebas (C, R, U×3, D×2, flujo completo)
tests/test_validaciones.py  5 pruebas (V-01…V-05)
reports/screenshots/    una captura por escenario, adjunta al informe HTML
```

**Total: 32 pruebas** (P-004 se expande en 3 casos por parametrización).

### Flags de línea de comandos

| Flag        | Defecto                              | Uso                          |
|-------------|--------------------------------------|------------------------------|
| `--app-url` | `http://localhost:8080/public/`      | App en otro host             |
| `--headed`  | desactivado                          | Ver el navegador / grabar    |
| `--timeout` | 15 s                                 | Límite de las esperas        |

## 4. Matriz de pruebas

### 4.1 Página (marker `pagina`)

| Id    | Prueba                         | Verificación                                                        |
|-------|--------------------------------|---------------------------------------------------------------------|
| P-001 | `test_p001_titulo_pagina`      | Título del documento: «Clientes CRUD»                               |
| P-002 | `test_p002_encabezado_visible` | H1 muestra «Clientes»                                               |
| P-003 | `test_p003_formulario_completo`| 4 campos presentes y vacíos; título «Nuevo cliente»; botón «Crear cliente»; «Cancelar» oculto |
| P-004 | `test_p004_datos_semilla_en_tabla` (×3) | Ana Torres, Carlos Ruiz y María Fernández aparecen con email, teléfono y ciudad correctos (Read sobre BD) |
| P-005 | `test_p005_botones_accion_por_fila` | Cada fila tiene botones «Editar» y «Eliminar»                       |

### 4.2 CRUD (marker `crud`)

| Id    | Prueba                          | Operación | Verificación                                                     |
|-------|---------------------------------|-----------|------------------------------------------------------------------|
| C-01  | `test_c01_creacion_cliente`     | Create    | Mensaje «Cliente creado correctamente.»; fila aparece; email correcto |
| R-01  | `test_r01_lectura_datos_creados`| Read      | Las 6 celdas de la fila nueva coinciden con los datos enviados; ID numérico; fecha no vacía |
| U-01  | `test_u01_actualizacion_cliente`| Update    | Mensaje «Cliente actualizado.»; fila antigua desaparece; celda de ciudad actualizada |
| U-02  | `test_u02_modo_edicion_carga_formulario` | Update  | «Editar» rellena los 4 campos; título «Editando cliente #N»; botón «Guardar cambios»; «Cancelar» visible |
| U-03  | `test_u03_cancelar_edicion`     | Update    | «Cancelar» restaura formulario: título y botón vuelven, campos vacíos |
| D-01  | `test_d01_eliminar_cliente`     | Delete    | Aceptar el diálogo: mensaje «Cliente #N eliminado.»; fila desaparece |
| D-02  | `test_d02_descartar_eliminar`   | Delete    | Descartar el diálogo: el cliente sigue en la tabla con sus datos |
| F-01  | `test_f01_flujo_completo_crud`  | C→R→U→R→D→R | Ciclo de vida completo de un registro en un solo test            |

### 4.3 Validación (marker `validacion`)

| Id    | Prueba                              | Verificación                                              |
|-------|-------------------------------------|-----------------------------------------------------------|
| V-01  | `test_v01_formulario_vacio`         | «El nombre es obligatorio.» + «El email es obligatorio.», sin mensaje de formulario |
| V-02  | `test_v02_email_invalido`           | `no-es-un-email` → «El email no es válido.», nombre sin error |
| V-03  | `test_v03_solo_email_falta`         | Solo el email se marca; nombre y teléfono quedan limpios  |
| V-04  | `test_v04_email_solo_arroba`        | `correo@` → «El email no es válido.»                     |
| V-05  | `test_v05_errores_se_limpian_al_editar` | Al entrar en modo edición los errores previos desaparecen |

### 4.4 Login y sesión (marker `login`)

| Id    | Prueba                            | Flujo   | Verificación                                                              |
|-------|-----------------------------------|---------|---------------------------------------------------------------------------|
| L-01  | `test_l01_login_correcto`         | Feliz   | Credenciales demo → redirección a `index.php` (fuera de `login.php`)     |
| L-02  | `test_l02_clave_incorrecta`       | Negativo| «Usuario o contraseña incorrectos.» y la página sigue siendo login       |
| L-03  | `test_l03_usuario_inexistente`    | Negativo| Mismo error genérico (no revela si el usuario existe)                    |
| L-04  | `test_l04_password_de_200_caracteres` | Límite | 200 caracteres se rechazan sin romper la app                            |
| L-05  | `test_l05_index_sin_sesion_redirige` | Seguridad | `index.php` sin sesión → 302 a `login.php`                             |
| L-06  | `test_l06_cerrar_sesion`          | Feliz   | «Cerrar sesión» destruye la sesión y vuelve a bloquear la app            |

### 4.5 Límites de campo (marker `limites`)

Límites fijados por `maxlength` en el HTML y por la validación de `app.js`;
el servidor repite la verificación en `api/clientes.php`.

| Id    | Prueba                               | Campo    | Valor de prueba            | Verificación                                                      |
|-------|--------------------------------------|----------|----------------------------|-------------------------------------------------------------------|
| B-01  | `test_b01_nombre_de_100_caracteres_se_crea` | nombre | 100 (límite exacto)   | Se crea y persiste                                                |
| B-02  | `test_b02_nombre_excede_limite_y_se_trunca` | nombre | 150 tecleados      | El campo se trunca a 100 (maxlength)                              |
| B-03  | `test_b03_telefono_de_20_caracteres_se_crea` | telefono | 20 (límite exacto) | Se crea y persiste                                                |
| B-04  | `test_b04_email_de_6_caracteres_se_crea` | email  | 6 (mínimo viable)      | `a@b.co` se crea y persiste                                       |
| B-05  | `test_b05_email_mas_largo_valido_se_crea` | email  | 69 (máximo válido)   | 64 de parte local + `@b.co`: se crea y persiste                   |
| B-06  | `test_b06_email_excede_limite_y_es_invalido` | email | 200 tecleados        | Se trunca a 150; como la parte local supera 64, «El email no es válido.» |

**Hallazgo de B-05:** PHP `FILTER_VALIDATE_EMAIL` exige ≤ 64 caracteres en la
parte local (RFC 5321), por lo que el email *válido* más largo que acepta la
app es de 69 caracteres, no de 150: `maxlength` delimita la entrada, no la
validez. La prueba documenta el límite real del servidor.

## 5. Decisiones de diseño

1. **Page Object Model.** Todos los localizadores viven en
   `pages/clientes_page.py`. Un cambio de HTML (p. ej. un `id`) obliga a
   tocar un solo archivo. Los tests se leen como un guion:
   `pagina.llenar_formulario(...)`, `pagina.guardar()`,
   `pagina.esperar_mensaje(...)`.

2. **Esperas explícitas, no `time.sleep`.** `WebDriverWait` con expected
   conditions (`visibility_of_element_located`, `text_to_be_present_in_element`,
   `alert_is_present`, …) y una lambda para condiciones que Selenium no trae
   (fila desaparece, valor de un `<input>`). El único wait implícito es de
   2 s, como red de seguridad tras re-renderizados.

3. **Datos aislados por prueba.** El fixture `datos_cliente_unicos` genera
   `Auto <uuid8>` + email `auto.<uuid8>@test.local`. Un fixture `autouse`
   (`_limpiar_clientes_de_prueba`) borra el registro al terminar cada prueba
   — también si la prueba falla. Consecuencia: el orden de ejecución no
   importa y la BD de semilla permanece intacta.

4. **Diálogos nativos.** La eliminación usa `confirm()`: el Page Object
   espera `EC.alert_is_present()` y acepta o descarta según el caso.

5. **`novalidate` en el formulario.** Sin este atributo, Firefox aplica su
   validación nativa de `type="email"` y bloquea el `submit` antes de que
   corra la validación propia de la app, por lo que los mensajes de la app
   serían inobservables para los casos V-02/V-04. Con `novalidate` la app
   controla todos los mensajes de error (coherente con su UI propia) y las
   pruebas validan la lógica real de la aplicación.

6. **Login por Page Object con navegador limpio.** `LoginPage` encapsula el
   formulario de acceso; el fixture `login_page` abre la vista en una sesión
   de navegador sin cookies y el fixture `pagina` inicia sesión con las
   credenciales demo (`admin` / `admin123`, semilla de `schema.sql`) antes de
   abrir Clientes. Cada prueba parte de un estado de sesión conocido: los
   tests de login verifican la ausencia de sesión y los de CRUD la presencia.

7. **Capturas automáticas por hook de pytest.** Un
   `pytest_runtest_makereport` (hookwrapper) toma una captura al final de
   cada escenario —y en el `setup` si este falla— guardándola en
   `reports/screenshots/` y adjuntándola al informe HTML vía
   `pytest_html.extras.image`. Un registro `_DRIVERS` en el fixture permite
   alcanzar el driver activo sin que la prueba lo declare como argumento.

## 6. Bots detectados por la suite

### 6.1 Mensaje incorrecto al actualizar (app.js)

**Síntoma:** `test_u01` esperaba «Cliente actualizado.» y la app mostraba
«Cliente creado correctamente.»

**Causa raíz:** en `guardarCliente`, `resetForm()` se llamaba antes de
elegir el texto del mensaje; `resetForm()` deja `idEnEdicion = null`, así
que el operador ternario siempre caía en la rama de creación.

**Corrección:**

```js
const eraCreacion = idEnEdicion === null;
resetForm();
mensaje.textContent = eraCreacion ? 'Cliente creado correctamente.' : 'Cliente actualizado.';
```

### 6.2 Charset latin1 al cargar el schema (Docker MySQL)

**Síntoma:** el registro semilla `María Fernández` aparecía como
`MarÃ­a FernÃ¡ndez` (UTF-8 leído como latin1).

**Causa raíz:** el entrypoint de MySQL aplicó `schema.sql` con client
charset latin1 pese a que el archivo está en UTF-8.

**Corrección:** `SET NAMES utf8mb4;` al inicio de `schema.sql` y `UPDATE`
con conversión binaria en la BD ya viva.

### 6.3 Detalles de Selenium corregidos durante el desarrollo

- `EC.text_to_be_present_in_element` devuelve `bool`, no el elemento: las
  esperas de texto usan la condición y luego leen el elemento por separado.
- El valor de un `<input>` no está en `.text` (siempre vacío): la espera de
  «el formulario se rellenó» compara el atributo `value` con una lambda.
- `send_keys` añade al contenido existente: `llenar_formulario` hace
  `clear()` antes, imprescindible en modo edición.

## 7. Resultados

```
32 passed in 115.68s
```

| Marker      | Pruebas | Estado |
|-------------|---------|--------|
| `login`     | 6       | ✅     |
| `limites`   | 6       | ✅     |
| `pagina`    | 6       | ✅     |
| `crud`      | 8       | ✅     |
| `validacion`| 5       | ✅     |

Cada prueba genera una captura en `reports/screenshots/`, adjunta al
informe HTML junto al resultado.

Informe HTML regenerable con:

```bash
python -m pytest --html=report.html --self-contained-html
```

## 8. Limitaciones y mejoras futuras

- Cobertura e2e de la vista de Clientes; no hay pruebas de la API en
  isolation (cubiertas de paso por estas) ni de otras vistas.
- Sin paralelización (una sola sesión de navegador); viable con
  `pytest-xdist` si la app soporta carga concurrente.
- El `--headed` es la forma de grabar el video; una alternativa es
  `ffmpeg` sobre el framebuffer en headless.
