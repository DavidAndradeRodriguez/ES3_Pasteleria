import datetime
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework.test import APITestCase
from .models import Linea, Producto, Encargo


class PasteleriaApiTests(APITestCase):
    def setUp(self):
        self.linea = Linea.objects.create(nombre="Tortas")
        img = SimpleUploadedFile("torta.jpg", b"file_content", content_type="image/jpeg")
        self.producto = Producto.objects.create(
            linea=self.linea,
            nombre="Torta Chocolate",
            fotografia=img,
            precio=15000,
            porciones=10,
            stock=5,
            disponible=True,
        )
        self.producto_oculto = Producto.objects.create(
            linea=self.linea,
            nombre="Torta Secreta",
            fotografia=img,
            precio=18000,
            porciones=12,
            stock=2,
            disponible=False,
        )
        self.cliente1 = User.objects.create_user("cliente1", email="c1@test.cl", password="Inacap.2026")
        self.cliente2 = User.objects.create_user("cliente2", email="c2@test.cl", password="Inacap.2026")
        self.staff = User.objects.create_user("cocina", email="cocina@test.cl", password="Inacap.2026", is_staff=True)

    def autenticar(self, username):
        resp = self.client.post("/api/token/", {"username": username, "password": "Inacap.2026"})
        token = resp.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_catalogo_publico_solo_disponibles(self):
        r = self.client.get("/api/productos/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data), 1)
        self.assertEqual(r.data[0]["nombre"], "Torta Chocolate")

    def test_crear_y_listar_encargo_propio_con_jwt(self):
        self.autenticar("cliente1")
        manana = (timezone.localdate() + datetime.timedelta(days=1)).isoformat()
        r = self.client.post("/api/encargos/", {"producto": self.producto.pk, "cantidad": 2, "fecha_retiro": manana})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["usuario"], "cliente1")
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 3)

        # cliente2 no debe ver el encargo de cliente1
        self.autenticar("cliente2")
        r2 = self.client.get("/api/encargos/")
        self.assertEqual(len(r2.data), 0)
        r_detalle = self.client.get(f"/api/encargos/{r.data['id']}/")
        self.assertEqual(r_detalle.status_code, 404)

    def test_patch_producto_solo_staff(self):
        self.autenticar("cliente1")
        r = self.client.patch(f"/api/productos/{self.producto.pk}/", {"stock": 20})
        self.assertEqual(r.status_code, 403)

        self.autenticar("cocina")
        r_ok = self.client.patch(f"/api/productos/{self.producto_oculto.pk}/", {"stock": 10, "disponible": True})
        self.assertEqual(r_ok.status_code, 200)
        self.assertEqual(r_ok.data["stock"], 10)