import re

from rest_framework import serializers

from .models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ['id', 'rut', 'nombre', 'correo', 'telefono']

    def validate_rut(self, value):
        # Normaliza: sin puntos, mayúscula. Debe traer guion verificador y no espacios.
        if ' ' in value:
            raise serializers.ValidationError('El RUT no debe contener espacios.')
        value = value.replace('.', '').upper()
        if not re.fullmatch(r'\d{7,8}-[\dK]', value):
            raise serializers.ValidationError(
                'Formato de RUT inválido. Use el formato 12345678-9 (con guion verificador).'
            )
        return value


class CategoriaServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaServicio
        fields = ['id', 'nombre', 'descripcion', 'activa']


class VehiculoSerializer(serializers.ModelSerializer):
    propietario_nombre = serializers.CharField(
        source='propietario.nombre', read_only=True
    )

    class Meta:
        model = Vehiculo
        fields = [
            'id', 'patente', 'marca', 'modelo', 'anio',
            'propietario', 'propietario_nombre',
        ]

    def validate_anio(self, value):
        if not 1960 <= value <= 2027:
            raise serializers.ValidationError(
                'El año debe estar entre 1960 y 2027.'
            )
        return value

    def validate_patente(self, value):
        value = value.strip().upper()
        if not re.fullmatch(r'[A-Z0-9]{6,10}', value):
            raise serializers.ValidationError(
                'La patente debe ser alfanumérica y tener al menos 6 caracteres.'
            )
        # Unicidad sobre el valor ya normalizado (evita duplicar "abcd12" y "ABCD12")
        qs = Vehiculo.objects.filter(patente=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError('Ya existe un vehículo con esta patente.')
        return value


class OrdenTrabajoSerializer(serializers.ModelSerializer):
    vehiculo_patente = serializers.CharField(source='vehiculo.patente', read_only=True)
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)

    class Meta:
        model = OrdenTrabajo
        fields = [
            'id', 'folio', 'vehiculo', 'vehiculo_patente',
            'categoria', 'categoria_nombre', 'diagnostico',
            'costo_total', 'estado', 'fecha_creacion',
        ]
        read_only_fields = ['fecha_creacion']

    def validate_costo_total(self, value):
        if value <= 0:
            raise serializers.ValidationError('El costo total debe ser mayor a 0.')
        return value

    def validate(self, data):
        # En PATCH puede faltar algún campo: se toma el valor actual de la instancia.
        def actual(campo):
            if campo in data:
                return data[campo]
            return getattr(self.instance, campo, None) if self.instance else None

        categoria = actual('categoria')
        if categoria is not None and not categoria.activa:
            raise serializers.ValidationError(
                {'categoria': 'No se puede asociar una orden a una categoría inactiva.'}
            )

        estado = actual('estado') or OrdenTrabajo.Estado.INGRESADA
        diagnostico = actual('diagnostico') or ''
        if estado == OrdenTrabajo.Estado.FINALIZADA and len(diagnostico.strip()) < 15:
            raise serializers.ValidationError(
                {'diagnostico': 'Para finalizar la orden el diagnóstico debe tener al menos 15 caracteres.'}
            )
        return data
