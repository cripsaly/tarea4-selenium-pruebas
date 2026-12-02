# Tarea 4: Pruebas Automatizadas con Selenium WebDriver

Proyecto de automatización de pruebas funcionales sobre una aplicación web de gestión de inventario (CRUD de productos con autenticación), desarrollado con **C# (.NET 10.0)**, **Selenium WebDriver** y un backend local en **Python (Flask + SQLite)**.

##  Enlaces del Proyecto

* **Tablero de Historias de Usuario (Jira):** [Ver Tablero KAN en Jira](https://itla-team-rc79mnj4.atlassian.net/jira/software/projects/KAN/boards/2?filter=&groupBy=none&atlOrigin=eyJpIjoiODgyMjBkMGI4ZGEzNGViYTlmOWVkOTk0MTgwZTA1MjgiLCJwIjoiaiJ9) *(Acceso habilitado para revisión)*
* **Repositorio de Código:** `https://github.com/cripsaly/tarea4-selenium-pruebas`

---

##  Tecnologías Utilizadas

* **Automatización de Pruebas:** C# / .NET 10.0, `Selenium.WebDriver` (v4.54.0) y Google ChromeDriver.
* **Aplicación Base (SUT):** Python 3, Flask y base de datos relacional SQLite (`productos.db`).
* **Gestión Ágil y Evidencias:** Jira Software (Historias de Usuario con criterios de aceptación y rechazo) y reportes automatizados en HTML con capturas de pantalla por escenario.

---

##  Cobertura de Pruebas (Historias de Usuario)

Las pruebas automatizadas validan **5 historias de usuario** (`HU-01` a `HU-05`), cubriendo **camino feliz**, **pruebas negativas** y **pruebas de límites**:

| ID | Historia de Usuario | Escenarios Automatizados | Estado |
| :--- | :--- | :--- | :---: |
| **HU-01** | Inicio de Sesión (Login) | Credenciales válidas, credenciales inválidas y campos vacíos. | ✅ Pasó |
| **HU-02** | Registro de Producto (Create) | Creación exitosa, validación de campos obligatorios y valores límite en precio/stock. | ✅ Pasó |
| **HU-03** | Consulta y Listado (Read) | Visualización de productos registrados y validación de búsqueda/filtrado. | ✅ Pasó |
| **HU-04** | Actualización de Producto (Update) | Edición de datos existentes y rechazo de formatos o límites inválidos. | ✅ Pasó |
| **HU-05** | Eliminación de Producto (Delete) | Eliminación de registro y verificación de que ya no figure en el listado. | ✅ Pasó |

---

##  Estructura del Repositorio

```text
tarea4-selenium-pruebas/
├── Tarea4.SeleniumPruebas/         # Proyecto C# (.NET 10.0) con pruebas en Selenium
│   ├── Program.cs                  # Suite principal de pruebas (HU-01 a HU-05) y generador HTML
│   ├── Tarea4.SeleniumPruebas.csproj
│   └── Tarea4.SeleniumPruebas.slnx
├── app.py                          # Servidor web Flask (Login + CRUD de productos)
├── crear_app.py                    # Script generador de la aplicación y esquema inicial
├── productos.db                    # Base de datos SQLite
├── test_selenium_crud.py           # Pruebas complementarias en Python/Selenium
└── salida_selenium.txt             # Log de ejecución de pruebas
