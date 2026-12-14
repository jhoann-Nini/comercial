# Informe final – Plan de pruebas del sistema comercial (actualización QA)

**Fecha de actualización:** 14 de diciembre de 2026  
**Universidad:** Universidad del Valle – Escuela de Ingeniería de Sistemas y Computación  
**Curso:** Calidad en Productos de Software  
**Trabajo:** Trabajo final – Noviembre de 2026  
**Profesor:** [Completar nombre del profesor]  
**Integrantes:** [Completar nombres y códigos]  
**Repositorio:** https://github.com/jhoann-Nini/comercial  
**Pull Request de cambios:** https://github.com/jhoann-Nini/comercial/pull/3

## Resumen ejecutivo

Se completó la documentación de funciones y métodos del código Python propio, se corrigieron los tres defectos exploratorios DEF-01, DEF-02 y DEF-03 y se incorporaron pruebas de regresión. La suite de CI ejecutó **52 pruebas: 52 aprobadas, 0 fallidas** en Python 3.12.16, Pytest 9.2.0 y MySQL 8.0.46.

La matriz ampliada contiene 20 casos unitarios (23 ejecuciones por parametrización) y 11 casos de integración (29 ejecuciones por parametrización). Se agregó documentación general y técnica. Los cambios se integraron a `main` mediante el PR #3 (commit `70870ef`), cuya ejecución de CI también aprobó las 52 pruebas.

## 1. Objetivos

- Documentar el plan de pruebas unitarias e integración con trazabilidad a los requisitos de servicio (RES).
- Documentar funciones y métodos de los módulos Python del proyecto, además de los archivos de pruebas.
- Corregir los defectos encontrados en las pruebas exploratorias.
- Agregar pruebas de regresión para impedir que los defectos reaparezcan.
- Mantener aislamiento y limpieza de datos de prueba.
- Registrar evidencia reproducible asociada a una versión concreta del código.

## 2. Alcance de los cambios

### 2.1 Código documentado

Se agregaron docstrings a las 116 funciones y métodos Python revisados (incluidas vistas, fixtures, helpers y pruebas) en:

- `app.py`
- `conexion.py`
- `models/clientes.py`
- `models/productos.py`
- `models/usuarios.py`
- `models/ventas.py`
- `routes/clientes.py`
- `routes/productos.py`
- `routes/usuarios.py`
- `routes/ventas.py`
- `tests/conftest.py`
- `tests/test_unitarias.py`
- `tests/test_integracion.py`
- `test_Unit_Integ.py` (ejemplo del profesor, no descubierto por la configuración actual de Pytest).

También se agregaron comentarios de documentación a las 2 funciones JavaScript propias en `static/js/ventas.js` y `static/js/detalleventa.js`.

Los docstrings describen el propósito y, según corresponda, argumentos, retornos, excepciones y efectos sobre la base de datos o archivos. No se modificó el comportamiento funcional solo para agregar comentarios.

### 2.2 Documentación agregada o actualizada

- `README.md`: instalación, configuración, ejecución y estructura del proyecto.
- `DOCUMENTACION_TECNICA.md`: arquitectura, módulos, rutas, reglas de negocio, base de datos, configuración y limitaciones.
- `PLAN_PRUEBAS.md`: matrices completas, trazabilidad RES, resultados y regresiones.

## 3. Defectos corregidos

| ID | Defecto original | Corrección aplicada | Prueba de regresión | Resultado |
|---|---|---|---|---|
| DEF-01 | Rutas de gestión de clientes permitían operaciones sin sesión; el riesgo se extendía a productos y usuarios. | Se incorporó el decorador `@requiere_sesion` a las rutas de gestión de clientes, productos y usuarios. La ruta pública `/login` permanece disponible para autenticación. | IT-09 prueba 18 rutas sin sesión. IT-11 comprueba que un POST anónimo no persiste un cliente. | Aprobado en CI. |
| DEF-02 | La conversión de cantidad a entero podía ocurrir fuera del manejo de errores y producir HTTP 500. | La conversión se realiza dentro de un bloque de validación y responde con un mensaje controlado cuando la entrada no es un entero. | IT-10 prueba cantidad `abc` en agregar y modificar detalle. | Aprobado en CI. |
| DEF-03 | Los modelos de clientes interpolaban identificadores y datos directamente en consultas SQL. | Se parametrizaron consultas de clientes, productos y usuarios. El ejemplo de pruebas del profesor también fue actualizado para usar parámetros en sus consultas dinámicas. | UT-20 prueba un identificador similar a una inyección SQL contra los tres modelos. | Aprobado en CI. |

La parametrización de consultas evita que el valor enviado se interprete como parte de la instrucción SQL. La prueba verifica el escenario de identificador malicioso documentado; no constituye una auditoría completa de todas las superficies de entrada.

## 4. Matriz y suite de pruebas actualizadas

| Suite | Casos identificados | Ejecuciones | Aprobadas | Fallidas |
|---|---:|---:|---:|---:|
| Unitarias | 20 | 23 | 23 | 0 |
| Integración | 11 | 29 | 29 | 0 |
| **Total** | **31** | **52** | **52** | **0** |

Casos nuevos:
- **UT-20:** identificadores SQL maliciosos contra los modelos Clientes, Productos y Usuarios (tres ejecuciones).
- **IT-09:** 18 rutas de gestión rechazan solicitudes sin sesión.
- **IT-10:** cantidad no numérica en agregar y modificar detalle (dos ejecuciones).
- **IT-11:** una solicitud anónima no crea un cliente en la base de datos.

Los casos originales de crédito, precio oficial, stock, cantidades positivas y recálculo en cadena se conservan.

## 5. Entorno de integración continua y evidencia

La ejecución de CI utilizada como evidencia de las 52 pruebas aprobadas:

- **GitHub Actions:** https://github.com/jhoann-Nini/comercial/actions/runs/49149956391
- **Commit probado:** `c94524bc818853e15e7c64c57134fefd17526483`
- **Python:** 3.12.16
- **Pytest:** 9.2.0
- **MySQL:** 8.0.46
- **Resultado:** `52 passed in 0.27s`.
- **Verificación tras la fusión:** la ejecución https://github.com/jhoann-Nini/comercial/actions/runs/49288435421 sobre `main` (commit `70870ef`) también terminó en éxito.

El workflow se actualizó para utilizar Python 3.12, atendiendo el requisito de Python 3.12 o superior mencionado en el enunciado. La base `tienda_test` se crea en el contenedor de CI y las pruebas requieren `COMERCIAL_TESTING=1` y un nombre de base que contenga `test`.

## 6. Aislamiento y limpieza

Se conserva la protección de configuración de pruebas y los fixtures que generan identificadores únicos. Los registros creados por las pruebas se anotan para eliminarlos al finalizar cada caso, respetando las relaciones entre detalle de venta, venta, productos y clientes.

La ejecución CI utiliza una base MySQL efímera. La limpieza y aislamiento deben seguir verificándose al ejecutar localmente con una base exclusiva de pruebas; nunca se deben utilizar credenciales ni bases productivas.

## 7. Hallazgos y limitaciones pendientes

Aunque DEF-01, DEF-02 y DEF-03 tienen corrección y regresiones aprobadas, permanecen aspectos que no forman parte de esta corrección:

1. **Concurrencia de ventas:** `obtener_siguiente_numero()` calcula `MAX(num_venta) + 1`; dos solicitudes simultáneas podrían obtener el mismo número. Requiere una estrategia atómica y pruebas de concurrencia.
2. **Almacenamiento de contraseñas:** el sistema usa SHA-512 sin sal. Se recomienda planificar migración a un algoritmo especializado para contraseñas, como Argon2id o bcrypt.
3. **Autorización por rol y CSRF:** exigir sesión no sustituye controles de permisos por rol ni protección CSRF.
4. **Cobertura de código:** no se ha medido todavía con `pytest-cov`; 52 pruebas aprobadas no equivalen a 100 % de cobertura.
5. **Seguridad integral:** las regresiones cubren los tres defectos identificados, pero no sustituyen una auditoría de seguridad o pruebas de penetración.

## 8. Estado de entrega

- Matriz unitaria: supera el mínimo de 12 casos.
- Matriz de integración: supera el mínimo de 5 flujos.
- Suite automatizada: 52 ejecuciones aprobadas en la evidencia indicada.
- Documentación del código: funciones y métodos propios documentados en los módulos revisados.
- Documentación general: README y documentación técnica agregados.
- DEF-01, DEF-02 y DEF-03: corregidos y con regresiones aprobadas.
- Cambios: integrados a `main` mediante el PR #3 (commit `70870ef`).

**Conclusión:** los entregables académicos de pruebas y documentación están ampliados y las regresiones para los tres defectos iniciales pasan en CI. El sistema no debe declararse libre de defectos; las limitaciones enumeradas en la sección 7 requieren trabajo adicional.
