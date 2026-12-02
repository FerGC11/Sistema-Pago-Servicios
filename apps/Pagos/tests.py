from django.test import TestCase
from django.urls import reverse

from apps.Clientes.models import clientes, colonias, direcciones
from apps.Pagos.models import informacionPagos


class RegistrarServicioTests(TestCase):
    def setUp(self):
        self.colonia = colonias.objects.create(cColonia='Centro')
        self.datos = {
            'cNombre': 'Ana', 'cApellidoPaterno': 'Perez',
            'cApellidoMaterno': 'Lopez', 'idColonia': self.colonia.pk,
            'cCalle': 'Principal', 'cNumero': '12',
            'iReferencia': '12345', 'iImporte': '500',
        }

    def test_registra_servicio_y_relaciones(self):
        response = self.client.post(reverse('pagos:registrarServicio'), self.datos)
        self.assertRedirects(response, reverse('pagos:indexPagos'), fetch_redirect_response=False)
        cliente = clientes.objects.get()
        self.assertEqual(cliente.idInfoPago.iReferencia, 12345)
        self.assertEqual(cliente.idDireccion.idColonia, self.colonia)
        self.assertEqual(direcciones.objects.count(), 1)

    def test_referencia_duplicada_no_crea_registros(self):
        informacionPagos.objects.create(iReferencia=12345)
        self.client.post(reverse('pagos:registrarServicio'), self.datos)
        self.assertEqual(informacionPagos.objects.count(), 1)
        self.assertFalse(clientes.objects.exists())
        self.assertFalse(direcciones.objects.exists())

    def test_permite_varios_servicios_sin_referencia(self):
        self.datos['iReferencia'] = ''
        self.client.post(reverse('pagos:registrarServicio'), self.datos)
        self.client.post(reverse('pagos:registrarServicio'), self.datos)
        self.assertEqual(clientes.objects.count(), 2)
