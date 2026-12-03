# Historias de usuario — Pruebas Selenium sobre CRUD de Clientes

Contenido listo para pegar en Jira (Cloud). Cada historia incluye
criterios de aceptación y de rechazo, y el mapeo a las pruebas
automatizadas que la verifican.

---

## US-01 — Acceso con credenciales válidas

**Como** usuario registrado,
**quiero** iniciar sesión con mi usuario y contraseña,
**para** acceder a la vista de Clientes.

**Criterios de aceptación:**

- [ ] Al enviar credenciales válidas, la aplicación redirige a la vista
      de Clientes (`index.php`).
- [ ] La sesión queda activa: la vista de Clientes y el API responden con
      `200` mientras la sesión exista.

**Criterios de rechazo:**

- [ ] Nada debe fallar si el navegador tiene cookies antiguas de otra
      sesión (cada inicio genera una sesión nueva).

**Pruebas que la verifican:** `L-01` (login), `C-01` (CRUD con sesión).

---

## US-02 — Rechazo de credenciales inválidas

**Como** usuario,
**quiero** que el sistema rechace un inicio de sesión incorrecto sin
revelar información,
**para** que un atacante no pueda descubrir usuarios válidos.

**Criterios de aceptación:**

- [ ] Contraseña incorrecta → mensaje «Usuario o contraseña incorrectos.»
      y permanezco en la pantalla de login.
- [ ] Usuario inexistente → el mismo mensaje genérico (no se distingue de
      la clave errónea).

**Criterios de rechazo:**

- [ ] El mensaje no debe indicar si el usuario existe.
- [ ] Una contraseña de 200 caracteres no debe romper la app ni generar
      un error 500 (se rechaza con el mensaje genérico).

**Pruebas que la verifican:** `L-02`, `L-03`, `L-04` (login).

---

## US-03 — Protección de la vista de Clientes y cierre de sesión

**Como** propietario de la aplicación,
**quiero** que la vista de Clientes y el API solo respondan a sesiones
activas,
**para** que ningún dato quede expuesto sin autenticación.

**Criterios de aceptación:**

- [ ] Abrir `index.php` sin sesión redirige a `login.php`.
- [ ] Consultar el API sin sesión devuelve `401` con cuerpo JSON.
- [ ] «Cerrar sesión» destruye la sesión: la vista y el API vuelven a
      exigir login.

**Criterios de rechazo:**

- [ ] Tras cerrar sesión, la URL de Clientes no debe seguir sirviendo
      datos.

**Pruebas que la verifican:** `L-05`, `L-06` (login).

---

## US-04 — Creación y consulta de clientes

**Como** operario,
**quiero** registrar clientes y verlos listados con sus datos,
**para** mantener la base de datos al día.

**Criterios de aceptación:**

- [ ] Al guardar un formulario válido aparece «Cliente creado
      correctamente.» y la fila nueva en la tabla.
- [ ] La fila muestra exactamente los datos enviados (nombre, email,
      teléfono, ciudad), con ID numérico y fecha de creación.

**Criterios de rechazo:**

- [ ] No debe crearse un registro si algún campo obligatorio está vacío.

**Pruebas que la verifican:** `C-01`, `R-01`, `F-01` (CRUD).

---

## US-05 — Edición y eliminación de clientes

**Como** operario,
**quiero** corregir y eliminar clientes,
**para** mantener los datos consistentes.

**Criterios de aceptación:**

- [ ] «Editar» rellena el formulario con los datos del cliente; el título
      indica el ID y el botón cambia a «Guardar cambios».
- [ ] «Cancelar» restaura el formulario a su estado inicial.
- [ ] Al guardar cambios aparece «Cliente actualizado.» y la fila refleja
      los nuevos datos.
- [ ] «Eliminar» muestra un diálogo de confirmación; al aceptar aparece
      «Cliente #N eliminado.» y la fila desaparece.

**Criterios de rechazo:**

- [ ] Descartar el diálogo de eliminación no debe borrar nada.
- [ ] Al actualizar no debe mostrar el mensaje de creación (mensaje
      incorrecto corregido — ver informe §6.1).

**Pruebas que la verifican:** `U-01`, `U-02`, `U-03`, `D-01`, `D-02`,
`F-01` (CRUD).

---

## US-06 — Validación del formulario y límites de campo

**Como** operario,
**quiero** que el formulario me avise antes de enviar datos inválidos,
**para** no registrar registros corruptos.

**Criterios de aceptación:**

- [ ] Formulario vacío → «El nombre es obligatorio.» y «El email es
      obligatorio.»
- [ ] Email mal formado → «El email no es válido.».
- [ ] El límite exacto de cada campo se acepta: nombre 100, teléfono 20,
      ciudad 100, y el email válido más largo (69 caracteres: 64 de parte
      local + `@b.co`, RFC 5321).

**Criterios de rechazo:**

- [ ] Escribir por encima del `maxlength` (nombre 150, teléfono/ciudad
      150, email 200) debe truncar el contenido en el propio campo, sin
      error.
- [ ] Un email truncado a 150 caracteres cuyo nombre local supere 64 debe
      rechazarse con «El email no es válido.» (el tamaño del campo no
      garantiza validez — ver informe §4.5).
- [ ] Los errores deben limpiarse al entrar en modo edición.

**Pruebas que la verifican:** `V-01`…`V-05` (validación), `B-01`…`B-06`
(límites).

---

## Resumen de mapeo

| Historia | Pruebas | Marker   |
|----------|---------|----------|
| US-01    | L-01, C-01 | `login`, `crud` |
| US-02    | L-02, L-03, L-04 | `login` |
| US-03    | L-05, L-06 | `login` |
| US-04    | C-01, R-01, F-01 | `crud` |
| US-05    | U-01…U-03, D-01, D-02, F-01 | `crud` |
| US-06    | V-01…V-05, B-01…B-06 | `validacion`, `limites` |

6 historias, 32 pruebas de Selenium, al menos una prueba por historia.
