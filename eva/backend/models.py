from django.db import models

# Create your models here.
#Sensores RFID (tarjetas o llaveros)
#1. Deben registrarse con un código único (UID/MAC)
#2. Tienen un estado (activo, inactivo, bloqueado, perdido)
#3. Pueden estar vinculados a un usuario o departamento
#o Usuarios con roles
#1. Admin
#2. Operador
#o Departamentos o zonas
#1. Representan espacios físicos o áreas
#2. Un sensor pertenece a un departamento
#o Eventos de acceso
#1. Acción generada cuando un sensor intenta ingresar
#2. Eventos manuales (abrir y cerrar barrera)
#3. Accesos permitidos o denegados
#o Barrera de acceso (estado)
#1. Estado: abierta / cerrada
#2. Control manual desde API (aunque no se use app móvil)

from django.db import models

# Create your models here.
from django.db import models
from django.conf import settings

class Rol(models.Model):
    nombre = models.CharField(max_length=50, unique=True, choices=[
        ('Admin', 'Administrador'),
        ('Operador', 'Operador'),
    ])

    def __str__(self):
        return self.get_nombre_display()

class Departamento(models.Model):
    nombre = models.CharField(max_length=120, unique=True) 

    def __str__(self):
        return self.nombre

class Usuario(models.Model):
    nombre = models.CharField(max_length=120)
    rol = models.ForeignKey(Rol, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.nombre


class Sensor(models.Model):
    ESTADOS = (
        ('activo', 'Activo'),
        ('inactivo', 'Inactivo'),
    )

    uid_mac = models.CharField(max_length=20, unique=True) 
    estado = models.CharField(max_length=10, choices=ESTADOS, default='activo')
    usuario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='sensores_rfid',
                                help_text="Usuario propietario de la tarjeta/llavero.")
    departamento = models.ForeignKey(Departamento, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='sensores',
                                     help_text="Departamento/Zona donde está asignado o en uso el sensor.")

    def __str__(self):
        return f"RFID: {self.uid_mac} ({self.get_estado_display()})"


class Barrera(models.Model):
    ESTADOS = (
        ('abierta', 'Abierta'),
        ('cerrada', 'Cerrada'),
    )

    nombre = models.CharField(max_length=120, unique=True)
    estado = models.CharField(max_length=10, choices=ESTADOS, default='cerrada',
                              help_text="Estado actual de la barrera (Abierta/Cerrada).")

    def __str__(self):
        return f"{self.nombre} ({self.get_estado_display()})"


class Evento(models.Model):
    TIPOS_ACCESO = (
        ('rfid', 'Acceso RFID'),
        ('manual', 'Control Manual'),
    )
    RESULTADOS = (
        ('permitido', 'Acceso Permitido'),
        ('denegado', 'Acceso Denegado'),
    )

    nombre = models.CharField(max_length=120, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    tipo_acceso = models.CharField(max_length=10, choices=TIPOS_ACCESO)
    resultado = models.CharField(max_length=10, choices=RESULTADOS, null=True, blank=True)

    sensor_usado = models.ForeignKey(Sensor, on_delete=models.SET_NULL, null=True, blank=True,
                                     help_text="Sensor RFID que intentó el acceso (si aplica).")
    barrera_afectada = models.ForeignKey(Barrera, on_delete=models.CASCADE,
                                         help_text="Barrera donde ocurrió el evento.")
    usuario_responsable = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True,
                                            help_text="Usuario que ejecutó la acción (ej. en control manual) o asociado al sensor.")

    def __str__(self):
        return f"[{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] {self.barrera_afectada.nombre} - {self.get_tipo_acceso_display()}: {self.get_resultado_display() or 'N/A'}"