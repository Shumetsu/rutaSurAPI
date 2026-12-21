from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from taller.models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo


class Command(BaseCommand):
    help = 'Crea roles, usuarios de prueba y los datos mínimos de la evaluación.'

    def handle(self, *args, **options):
        # Roles y usuarios
        for nombre in ('Administrador', 'Tecnico', 'Cliente'):
            Group.objects.get_or_create(name=nombre)
        usuarios = [
            ('admin_rutasur', 'Admin12345!', 'Administrador'),
            ('tecnico1', 'Tecnico12345!', 'Tecnico'),
            ('cliente1', 'Cliente12345!', 'Cliente'),
        ]
        for username, password, grupo in usuarios:
            u, creado = User.objects.get_or_create(username=username)
            if creado:
                u.set_password(password)
                u.save()
            u.groups.add(Group.objects.get(name=grupo))

        # 3 clientes
        c1, _ = Cliente.objects.get_or_create(rut='12345678-5', defaults=dict(nombre='Transportes Maule Ltda.', correo='contacto@maule.cl', telefono='+56971234567'))
        c2, _ = Cliente.objects.get_or_create(rut='9876543-3', defaults=dict(nombre='Agrícola Los Andes SpA', correo='admin@losandes.cl', telefono='+56972345678'))
        c3, _ = Cliente.objects.get_or_create(rut='15678901-K', defaults=dict(nombre='Logística del Sur S.A.', correo='ventas@logisur.cl', telefono='+56973456789'))

        # 3 categorías (2 activas, 1 inactiva)
        k1, _ = CategoriaServicio.objects.get_or_create(nombre='Mantención Preventiva', defaults=dict(descripcion='Cambio de aceite, filtros y revisión general.', activa=True))
        k2, _ = CategoriaServicio.objects.get_or_create(nombre='Frenos', defaults=dict(descripcion='Revisión y cambio de pastillas, discos y líquido.', activa=True))
        k3, _ = CategoriaServicio.objects.get_or_create(nombre='Diagnóstico Electrónico', defaults=dict(descripcion='Escaneo de fallas con equipo especializado.', activa=False))

        # 4 vehículos
        v1, _ = Vehiculo.objects.get_or_create(patente='BCDF12', defaults=dict(marca='Toyota', modelo='Hilux', anio=2020, propietario=c1))
        v2, _ = Vehiculo.objects.get_or_create(patente='GHJK34', defaults=dict(marca='Hyundai', modelo='H1', anio=2018, propietario=c1))
        v3, _ = Vehiculo.objects.get_or_create(patente='LMNP56', defaults=dict(marca='Ford', modelo='Ranger', anio=2022, propietario=c2))
        v4, _ = Vehiculo.objects.get_or_create(patente='RSTV78', defaults=dict(marca='Mercedes-Benz', modelo='Sprinter', anio=2019, propietario=c3))

        # 6 órdenes
        ordenes = [
            ('OT-0001', v1, k1, 'Ingreso para mantención de 10.000 km.', 85000, 'INGRESADA'),
            ('OT-0002', v2, k2, 'Pastillas delanteras desgastadas, ruido al frenar.', 120000, 'EN_REPARACION'),
            ('OT-0003', v3, k1, 'Mantención completa realizada sin observaciones.', 95000, 'FINALIZADA'),
            ('OT-0004', v4, k2, 'Cambio de discos y pastillas traseras terminado.', 210000, 'FINALIZADA'),
            ('OT-0005', v1, k2, 'Vibración al frenar a alta velocidad en carretera.', 150000, 'EN_REPARACION'),
            ('OT-0006', v3, k2, 'Pedal de freno esponjoso, pendiente de revisión.', 60000, 'INGRESADA'),
        ]
        for folio, v, k, diag, costo, estado in ordenes:
            OrdenTrabajo.objects.get_or_create(folio=folio, defaults=dict(vehiculo=v, categoria=k, diagnostico=diag, costo_total=costo, estado=estado))
        self.stdout.write(self.style.SUCCESS('Datos cargados correctamente.'))
