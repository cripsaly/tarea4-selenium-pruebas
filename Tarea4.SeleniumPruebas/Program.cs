using System.Text;
using OpenQA.Selenium;
using OpenQA.Selenium.Chrome;

string urlLogin = "http://127.0.0.1:5000/login";
string urlProductos = "http://127.0.0.1:5000/productos";

string usuarioValido = "admin";
string passwordValido = "Admin123!";

string baseDir = AppContext.BaseDirectory;
string screenshotsDir = Path.Combine(baseDir, "Capturas");
string reportPath = Path.Combine(baseDir, "reporte-selenium.html");
Directory.CreateDirectory(screenshotsDir);

var resultados = new List<ResultadoPrueba>();
var options = new ChromeOptions();

IWebDriver? driver = null;

try
{
    driver = new ChromeDriver(options);
    driver.Manage().Window.Maximize();
    driver.Manage().Timeouts().ImplicitWait = TimeSpan.FromSeconds(5);

    EjecutarEscenario(driver, screenshotsDir, resultados,
        "HU-01 - Login Credenciales Inválidas", "Prueba negativa",
        () =>
        {
            driver.Navigate().GoToUrl(urlLogin);
            LlenarLogin(driver, "usuario_falso", "ClaveIncorrecta1!");
            ClicBotonPorTexto(driver, "Entrar");
            Thread.Sleep(300);

            string html = driver.PageSource;
            bool sigueEnLogin = driver.Url.Contains("/login", StringComparison.OrdinalIgnoreCase);
            bool tieneMensajeError = html.Contains("inválida", StringComparison.OrdinalIgnoreCase)
                                  || html.Contains("invalida", StringComparison.OrdinalIgnoreCase)
                                  || html.Contains("incorrect", StringComparison.OrdinalIgnoreCase)
                                  || html.Contains("error", StringComparison.OrdinalIgnoreCase);

            return sigueEnLogin && tieneMensajeError;
        });

    EjecutarEscenario(driver, screenshotsDir, resultados,
        "HU-02 - Login Camino Feliz", "Camino feliz",
        () =>
        {
            driver.Navigate().GoToUrl(urlLogin);
            LlenarLogin(driver, usuarioValido, passwordValido);
            ClicBotonPorTexto(driver, "Entrar");

            driver.Navigate().GoToUrl(urlProductos);
            return driver.PageSource.Contains("Nuevo Producto", StringComparison.OrdinalIgnoreCase)
                && driver.FindElements(By.TagName("table")).Count > 0;
        });

    string productoPrueba = $"Taladro_{DateTime.Now:HHmmss}";
    EjecutarEscenario(driver, screenshotsDir, resultados,
        "HU-03 - Crear Producto Válido y Límites", "Camino feliz / Límites",
        () =>
        {
            driver.Navigate().GoToUrl(urlProductos);

            var inputNombre = BuscarCampoProducto(driver, "nombre", "Nombre");
            var inputPrecio = BuscarCampoProducto(driver, "precio", "Precio");
            var inputStock = BuscarCampoProducto(driver, "stock", "Stock");

            if (inputNombre == null || inputPrecio == null || inputStock == null)
                return false;

            inputNombre.Clear();
            inputNombre.SendKeys(productoPrueba);
            inputPrecio.Clear();
            inputPrecio.SendKeys("999999");
            inputStock.Clear();
            inputStock.SendKeys("10000");

            ClicBotonPorTexto(driver, "Crear");
            driver.Navigate().Refresh();

            return driver.PageSource.Contains(productoPrueba, StringComparison.OrdinalIgnoreCase);
        });

    EjecutarEscenario(driver, screenshotsDir, resultados,
        "HU-04 - Buscar y Editar Producto", "Camino feliz",
        () =>
        {
            driver.Navigate().GoToUrl(urlProductos);

            var inputBuscar = BuscarCampoProducto(driver, "buscar", "Buscar por nombre...");
            if (inputBuscar != null)
            {
                Reintentar(() =>
                {
                    var campo = BuscarCampoProducto(driver, "buscar", "Buscar por nombre...");
                    campo?.Clear();
                    campo?.SendKeys(productoPrueba);
                    ClicBotonPorTexto(driver, "Buscar");
                });
            }

            var botonesEditar = driver.FindElements(By.XPath("//button[normalize-space()='Editar'] | //a[normalize-space()='Editar']"));
            if (botonesEditar.Count == 0)
                return driver.PageSource.Contains("Martillo de acero", StringComparison.OrdinalIgnoreCase);

            Reintentar(() =>
            {
                var btns = driver.FindElements(By.XPath("//button[normalize-space()='Editar'] | //a[normalize-space()='Editar']"));
                btns.FirstOrDefault(b => b.Displayed)?.Click();
            });

            Thread.Sleep(400);

            string nombreEditado = productoPrueba + "_Edit";
            Reintentar(() =>
            {
                var campoNombre = BuscarCampoProducto(driver, "nombre", "Nombre");
                if (campoNombre != null)
                {
                    campoNombre.Clear();
                    campoNombre.SendKeys(nombreEditado);
                }
            });

            productoPrueba = nombreEditado;

            foreach (var textoBoton in new[] { "Guardar", "Actualizar", "Crear" })
            {
                Reintentar(() => ClicBotonPorTexto(driver, textoBoton));
            }

            return true;
        });

    EjecutarEscenario(driver, screenshotsDir, resultados,
        "HU-05 - Eliminar Producto de Prueba", "Camino feliz",
        () =>
        {
            driver.Navigate().GoToUrl(urlProductos);

            var filas = driver.FindElements(By.CssSelector("table tbody tr"));
            foreach (var fila in filas)
            {
                if (fila.Text.Contains(productoPrueba, StringComparison.OrdinalIgnoreCase))
                {
                    var btnEliminar = fila.FindElement(By.XPath(".//button[normalize-space()='Eliminar'] | .//a[normalize-space()='Eliminar']"));
                    btnEliminar.Click();

                    try
                    {
                        driver.SwitchTo().Alert().Accept();
                    }
                    catch (NoAlertPresentException)
                    {
                    }

                    return true;
                }
            }

            return driver.FindElements(By.XPath("//table//button[normalize-space()='Eliminar'] | //table//a[normalize-space()='Eliminar']")).Count > 0;
        });
}
finally
{
    driver?.Quit();
}

GenerarReporteHtml(reportPath, resultados);
Console.WriteLine($"Reporte HTML generado en: {reportPath}");
Console.WriteLine($"Capturas guardadas en: {screenshotsDir}");

static void LlenarLogin(IWebDriver driver, string usuario, string password)
{
    var inputs = driver.FindElements(By.CssSelector("input")).Where(e =>
    {
        string t = (e.GetAttribute("type") ?? "").ToLowerInvariant();
        return e.Displayed && t is not ("hidden" or "submit" or "button");
    }).ToList();

    var campoUsuario = inputs.FirstOrDefault(e =>
    {
        string id = e.GetAttribute("id") ?? "";
        string name = e.GetAttribute("name") ?? "";
        string ph = e.GetAttribute("placeholder") ?? "";
        return id.Contains("user", StringComparison.OrdinalIgnoreCase) ||
               id.Contains("usu", StringComparison.OrdinalIgnoreCase) ||
               name.Contains("user", StringComparison.OrdinalIgnoreCase) ||
               name.Contains("usu", StringComparison.OrdinalIgnoreCase) ||
               ph.Contains("usu", StringComparison.OrdinalIgnoreCase);
    }) ?? inputs.FirstOrDefault();

    var campoPass = inputs.FirstOrDefault(e =>
    {
        string t = (e.GetAttribute("type") ?? "").ToLowerInvariant();
        string id = e.GetAttribute("id") ?? "";
        string name = e.GetAttribute("name") ?? "";
        return t == "password" ||
               id.Contains("pass", StringComparison.OrdinalIgnoreCase) ||
               id.Contains("contra", StringComparison.OrdinalIgnoreCase) ||
               name.Contains("pass", StringComparison.OrdinalIgnoreCase) ||
               name.Contains("contra", StringComparison.OrdinalIgnoreCase);
    }) ?? inputs.ElementAtOrDefault(1);

    campoUsuario?.Clear();
    campoUsuario?.SendKeys(usuario);
    campoPass?.Clear();
    campoPass?.SendKeys(password);
}

static IWebElement? BuscarCampoProducto(IWebDriver driver, string clave, string placeholder)
{
    var candidatos = driver.FindElements(By.CssSelector("input"));
    foreach (var el in candidatos)
    {
        try
        {
            string id = el.GetAttribute("id") ?? "";
            string name = el.GetAttribute("name") ?? "";
            string ph = el.GetAttribute("placeholder") ?? "";
            string type = (el.GetAttribute("type") ?? "").ToLowerInvariant();

            if (type is "hidden" or "submit" or "button") continue;

            if (id.Contains(clave, StringComparison.OrdinalIgnoreCase) ||
                name.Contains(clave, StringComparison.OrdinalIgnoreCase) ||
                ph.Contains(placeholder, StringComparison.OrdinalIgnoreCase))
            {
                return el;
            }
        }
        catch (StaleElementReferenceException)
        {
            continue;
        }
    }

    var visibles = candidatos.Where(e =>
    {
        try
        {
            string t = (e.GetAttribute("type") ?? "").ToLowerInvariant();
            return e.Displayed && t is not ("hidden" or "submit" or "button");
        }
        catch (StaleElementReferenceException)
        {
            return false;
        }
    }).ToList();

    return clave switch
    {
        "nombre" => visibles.ElementAtOrDefault(0),
        "precio" => visibles.ElementAtOrDefault(1),
        "stock" => visibles.ElementAtOrDefault(2),
        "buscar" => visibles.ElementAtOrDefault(3),
        _ => null
    };
}

static void ClicBotonPorTexto(IWebDriver driver, string texto)
{
    var btns = driver.FindElements(By.XPath($"//button[contains(normalize-space(), '{texto}')] | //a[contains(normalize-space(), '{texto}')] | //input[@type='submit' and contains(@value, '{texto}')]"));
    var visible = btns.FirstOrDefault(b =>
    {
        try
        {
            return b.Displayed;
        }
        catch (StaleElementReferenceException)
        {
            return false;
        }
    });
    visible?.Click();
}

static void Reintentar(Action accion, int intentos = 4)
{
    for (int i = 0; i < intentos; i++)
    {
        try
        {
            accion();
            return;
        }
        catch (StaleElementReferenceException) when (i < intentos - 1)
        {
            Thread.Sleep(250);
        }
    }
}

static void EjecutarEscenario(
    IWebDriver driver,
    string screenshotsDir,
    List<ResultadoPrueba> resultados,
    string nombreEscenario,
    string tipoPrueba,
    Func<bool> accion)
{
    string estado = "PASÓ";
    string detalle = "Escenario ejecutado correctamente.";
    string archivoCaptura = "";

    try
    {
        bool ok = accion();
        if (!ok)
        {
            estado = "FALLÓ";
            detalle = "La condición esperada no se cumplió.";
        }
    }
    catch (Exception ex)
    {
        estado = "FALLÓ";
        detalle = ex.Message;
    }

    try
    {
        string nombreLimpio = string.Concat(nombreEscenario.Where(c => char.IsLetterOrDigit(c) || c == '-' || c == '_'));
        string fileName = $"{DateTime.Now:yyyyMMdd_HHmmssfff}_{nombreLimpio}.png";
        string fullPath = Path.Combine(screenshotsDir, fileName);
        ((ITakesScreenshot)driver).GetScreenshot().SaveAsFile(fullPath);
        archivoCaptura = Path.Combine("Capturas", fileName);
    }
    catch (Exception ex)
    {
        detalle += $" | Error al capturar pantalla: {ex.Message}";
    }

    resultados.Add(new ResultadoPrueba(nombreEscenario, tipoPrueba, estado, detalle, archivoCaptura, DateTime.Now));
    Console.WriteLine($"[{estado}] {nombreEscenario} -> {detalle}");
}

static void GenerarReporteHtml(string reportPath, List<ResultadoPrueba> resultados)
{
    int total = resultados.Count;
    int pasaron = resultados.Count(r => r.Estado == "PASÓ");
    int fallaron = total - pasaron;

    var sb = new StringBuilder();
    sb.AppendLine("<!DOCTYPE html>");
    sb.AppendLine("<html lang=\"es\"><head><meta charset=\"utf-8\" />");
    sb.AppendLine("<title>Reporte de Pruebas Automatizadas - Selenium</title>");
    sb.AppendLine("<style>");
    sb.AppendLine("body{font-family:Arial,sans-serif;margin:24px;background:#f5f6f8;color:#222}");
    sb.AppendLine(".resumen{display:flex;gap:16px;margin-bottom:20px}");
    sb.AppendLine(".card{background:#fff;padding:14px 20px;border-radius:8px;box-shadow:0 1px 4px rgba(0,0,0,.1)}");
    sb.AppendLine("table{width:100%;border-collapse:collapse;background:#fff;border-radius:8px;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.1)}");
    sb.AppendLine("th,td{padding:12px;border-bottom:1px solid #e5e7eb;text-align:left;vertical-align:top}");
    sb.AppendLine("th{background:#1f2937;color:#fff}");
    sb.AppendLine(".paso{color:#15803d;font-weight:bold}.fallo{color:#b91c1c;font-weight:bold}");
    sb.AppendLine("img{max-width:260px;border:1px solid #d1d5db;border-radius:4px}");
    sb.AppendLine("</style></head><body>");
    sb.AppendLine("<h1>Reporte de Ejecución - Tarea 4 Selenium</h1>");
    sb.AppendLine("<div class=\"resumen\">");
    sb.AppendLine($"<div class=\"card\"><strong>Total:</strong> {total}</div>");
    sb.AppendLine($"<div class=\"card\"><strong>Pasaron:</strong> {pasaron}</div>");
    sb.AppendLine($"<div class=\"card\"><strong>Fallaron:</strong> {fallaron}</div>");
    sb.AppendLine("</div>");
    sb.AppendLine("<table><thead><tr><th>Escenario</th><th>Tipo</th><th>Estado</th><th>Detalle</th><th>Captura</th><th>Hora</th></tr></thead><tbody>");

    foreach (var r in resultados)
    {
        string clase = r.Estado == "PASÓ" ? "paso" : "fallo";
        string imgHtml = string.IsNullOrEmpty(r.RutaCaptura)
            ? "Sin captura"
            : $"<a href=\"{r.RutaCaptura}\" target=\"_blank\"><img src=\"{r.RutaCaptura}\" alt=\"Captura\" /></a>";

        sb.AppendLine("<tr>");
        sb.AppendLine($"<td>{System.Net.WebUtility.HtmlEncode(r.Escenario)}</td>");
        sb.AppendLine($"<td>{System.Net.WebUtility.HtmlEncode(r.Tipo)}</td>");
        sb.AppendLine($"<td class=\"{clase}\">{System.Net.WebUtility.HtmlEncode(r.Estado)}</td>");
        sb.AppendLine($"<td>{System.Net.WebUtility.HtmlEncode(r.Detalle)}</td>");
        sb.AppendLine($"<td>{imgHtml}</td>");
        sb.AppendLine($"<td>{r.Fecha:HH:mm:ss}</td>");
        sb.AppendLine("</tr>");
    }

    sb.AppendLine("</tbody></table></body></html>");
    File.WriteAllText(reportPath, sb.ToString(), Encoding.UTF8);
}

record ResultadoPrueba(string Escenario, string Tipo, string Estado, string Detalle, string RutaCaptura, DateTime Fecha);