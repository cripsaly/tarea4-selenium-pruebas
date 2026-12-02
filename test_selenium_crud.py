import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = "http://127.0.0.1:5000"


class TestFlaskCrudSelenium(unittest.TestCase):
    def setUp(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 10)

    def tearDown(self):
        time.sleep(1)
        self.driver.quit()

    def login_admin(self):
        self.driver.get(f"{BASE_URL}/login")
        self.wait.until(EC.presence_of_element_located((By.ID, "usuario"))).send_keys("admin")
        self.driver.find_element(By.ID, "contrasena").send_keys("Admin123!")
        self.driver.find_element(By.ID, "btn-login").click()
        self.wait.until(EC.presence_of_element_located((By.ID, "tabla-productos")))

    def test_01_login_invalido_y_valido(self):
        self.driver.get(f"{BASE_URL}/login")
        self.wait.until(EC.presence_of_element_located((By.ID, "usuario"))).send_keys("admin")
        self.driver.find_element(By.ID, "contrasena").send_keys("ClaveMala123")
        self.driver.find_element(By.ID, "btn-login").click()
        msg_err = self.wait.until(EC.presence_of_element_located((By.ID, "mensaje-flash"))).text
        self.assertIn("Credenciales invalidas", msg_err)

        self.login_admin()
        usuario_txt = self.driver.find_element(By.ID, "usuario-actual").text
        self.assertEqual(usuario_txt, "admin")

    def test_02_crear_buscar_editar_y_eliminar_producto(self):
        self.login_admin()

        # Crear producto
        nombre_prod = "Alicate de presion"
        self.driver.find_element(By.ID, "nombre").send_keys(nombre_prod)
        self.driver.find_element(By.ID, "precio").send_keys("320.5")
        self.driver.find_element(By.ID, "stock").send_keys("15")
        self.driver.find_element(By.ID, "btn-guardar").click()

        msg_ok = self.wait.until(EC.presence_of_element_located((By.ID, "mensaje-flash"))).text
        self.assertIn("Producto creado correctamente", msg_ok)

        # Buscar producto
        campo_buscar = self.driver.find_element(By.ID, "buscar")
        campo_buscar.clear()
        campo_buscar.send_keys("Alicate")
        self.driver.find_element(By.ID, "btn-buscar").click()
        self.wait.until(EC.text_to_be_present_in_element((By.ID, "tabla-productos"), nombre_prod))

        # Editar producto (primera fila coincidente)
        fila = self.driver.find_element(By.XPATH, f"//table[@id='tabla-productos']/tbody/tr[contains(., '{nombre_prod}')]")
        fila.find_element(By.CLASS_NAME, "btn-editar").click()

        campo_precio = self.wait.until(EC.presence_of_element_located((By.ID, "precio")))
        campo_precio.clear()
        campo_precio.send_keys("350")
        campo_stock = self.driver.find_element(By.ID, "stock")
        campo_stock.clear()
        campo_stock.send_keys("20")
        self.driver.find_element(By.ID, "btn-guardar").click()

        msg_upd = self.wait.until(EC.presence_of_element_located((By.ID, "mensaje-flash"))).text
        self.assertIn("Producto actualizado correctamente", msg_upd)

        # Eliminar producto
        fila_upd = self.driver.find_element(By.XPATH, f"//table[@id='tabla-productos']/tbody/tr[contains(., '{nombre_prod}')]")
        fila_upd.find_element(By.CLASS_NAME, "btn-eliminar").click()

        msg_del = self.wait.until(EC.presence_of_element_located((By.ID, "mensaje-flash"))).text
        self.assertIn("Producto eliminado correctamente", msg_del)


if __name__ == "__main__":
    unittest.main(verbosity=2)