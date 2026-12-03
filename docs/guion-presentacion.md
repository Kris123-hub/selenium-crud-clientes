# Guion — Presentación en video de la suite de pruebas Selenium

Duración objetivo: ~5 minutos. La presentación se hace en vivo con el
navegador visible (`python -m pytest --headed`) y la app corriendo en
Docker.

---

## 1. Apertura (0:00 – 0:30)

> «Hola. Hoy les muestro cómo probé de extremo a extremo la aplicación
> CRUD de clientes que desarrollé con PHP, MySQL y JavaScript. La idea:
> que un navegador real haga lo que haría un usuario — crear, leer,
> actualizar y eliminar clientes — y que el framework de pruebas avise si
> algo no se comporta como debe.»

**En pantalla:** la app corriendo en el navegador, con la tabla de
clientes.

---

## 2. La app bajo prueba (0:30 – 1:00)

> «La aplicación corre en Docker: un contenedor con Apache y PHP, y otro
> con MySQL. Esta es la vista que voy a probar: un formulario para crear
> o editar clientes y una tabla con los registros. Todo lo que vean
> ahora es lo que las pruebas automatizadas verifican.»

**En pantalla:** recorrido manual rápido — crear un cliente, editar uno,
eliminar uno. (Opcional: mostrar los 2 contenedores con
`docker compose ps`.)

---

## 3. Arquitectura de la suite (1:00 – 2:00)

> «Las pruebas están escritas en Python con Selenium y pytest, usando el
> patrón Page Object. Esto es importante: los localizadores del HTML —
> IDs, XPath, CSS — viven en un solo archivo, `clientes_page.py`. Los
> tests solo llaman a métodos de alto nivel como 'llenar formulario',
> 'guardar' o 'esperar mensaje'. Si mañana cambio un `id` del HTML, solo
> toco el Page Object, no veinte pruebas.»

**En pantalla:** abrir `pages/clientes_page.py` en el editor; resaltar
`llenar_formulario` y `esperar_mensaje`.

> «Cada prueba trabaja con un cliente único, generado con un sufijo
> aleatorio, y un fixture la limpia al terminar, pase o falle. Por eso el
> orden de ejecución no importa y los datos semilla — Ana, Carlos y María
> — permanecen intactos.»

**En pantalla:** `conftest.py`, fixture `datos_cliente_unicos`.

---

## 4. Ejecución en vivo (2:00 – 3:30)

> «Ejecuto la suite completa con el navegador visible para que vean lo
> que hace en cada prueba.»

**En pantalla:**

```bash
python -m pytest --headed
```

> «Mientras corre, fíjense en tres cosas. Primero, esperas explícitas:
> Selenium no duerme, espera a que la fila aparezca, a que el mensaje de
> confirmación se pinte, a que el diálogo de eliminación salga. Segundo,
> la prueba de flujo completo: crea, lee, actualiza, vuelve a leer,
> elimina y confirma la ausencia — el ciclo de vida completo de un
> registro. Tercero, las pruebas de validación: el formulario vacío marca
> nombre y email; un email mal formado muestra el error de formato; y al
> entrar en modo edición los errores anteriores desaparecen.»

**En pantalla:** el navegador ejecutando las pruebas, mostrando Firefox
llenando el formulario, clicando Editar/Eliminar y aceptando el diálogo.

> «Al terminar: treinta y dos pruebas, todas en verde.»

**En pantalla:** salida de pytest con `32 passed`.

---

## 5. Lo que la suite descubrió (3:30 – 4:30)

> «Y aquí viene la parte que más me gustó: las pruebas encontraron dos
> bots reales.»

> «El primero estaba en el JavaScript de la app. Al actualizar un cliente,
> el código limpiaba el formulario antes de decidir qué mensaje mostrar, y
> al limpiar se borraba la marca de 'estoy editando'. Resultado: la app
> decía 'Cliente creado correctamente' también al actualizar. Mi prueba
> de actualización esperaba el mensaje correcto y falló, así que corregí
> la app capturando el estado antes del reset.»

**En pantalla:** el diff de `app.js` (una línea).

> «El segundo era de configuración: el contenedor de MySQL cargaba el
> script de inicialización con el charset equivocado, y 'María
> Fernández' aparecía como 'María ña ñndez'. La prueba de datos semilla
> lo detectó de inmediato. Un mensaje de 'SET NAMES utf8mb4' en el script
> lo arregló.»

**En pantalla:** la prueba `P-004` pasando con el nombre correcto.

> «Además de los bots, las pruebas de límite descubrieron algo que nadie
> había documentado: el campo de email admite hasta 150 caracteres, pero el
> servidor PHP solo valida hasta 64 en la parte local, por el estándar RFC
> 5321. Es decir, el email válido más largo de la app tiene 69 caracteres.
> El límite real no lo pinta el HTML, lo impone el servidor — y solo lo
> vemos porque la prueba midió el borde.»

> «Eso es lo que busco con las pruebas automatizadas: que el error se
> descubra en el primer minuto, no cuando un usuario lo pisa.»

---

## 6. Cierre y reproducibilidad (4:30 – 5:00)

> «Para reproducirlo: `docker compose up -d` en la app, `pip install -r
> requirements.txt` aquí, y `python -m pytest`. El informe HTML se
> genera con una sola flag. Hay cinco grupos de pruebas — login, límites,
> página, CRUD y validación — que se filtran por markers. En este proyecto
> quedaron treinta y dos pruebas que cubren el acceso protegido y el ciclo
> completo de un registro; si la app crece, el patrón Page Object escala
> sin cambiar la forma de escribir tests. Gracias.»

**En pantalla:**

```bash
python -m pytest --html=report.html --self-contained-html
```

y el informe HTML abierto.

---

## Notas de grabación

- Antes de grabar, confirmar `docker compose ps` con ambos contenedores
  healthy.
- Usar `--headed` para la grabación; la suite también pasa en headless.
- Si una prueba falla en vivo (raro, pero posible por timing), no
  reinventar el guion: narrarlo como «fíjense cómo el timeout avisa» y
  mostrar el stacktrace — es parte del valor de la suite.
- La app debe tener `novalidate` en el formulario (ya aplicado): sin él,
  Firefox intercepta los submits de email inválido y las pruebas
  V-02/V-04 no verían los mensajes de la app.
