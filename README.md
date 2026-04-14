# Sistema de Gestión Residencial

Sistema de gestión integral para conjuntos residenciales desarrollado en Python 3 con interfaz gráfica moderna.

## Características

- **Tema Oscuro Moderno**: Interfaz con colores oscuros y acentos vibrantes
- **5 Módulos de Gestión**: Unidades, Propietarios, Residentes, Contratistas, Parqueaderos
- **Base de Datos SQLite**: Almacenamiento local automático
- **CRUD Completo**: Crear, Leer, Actualizar y Eliminar registros
- **Validaciones**: Validación de datos en tiempo real
- **Relaciones**: Vinculación lógica entre módulos (residentes → unidades, etc.)

## Requisitos

- Python 3.8 o superior
- customtkinter 5.2.0 o superior

## Instalación

1. **Clonar o copiar el proyecto**:
   ```bash
   cd /home/africano/proyectos/phyton/residencial
   ```

2. **Crear entorno virtual (opcional pero recomendado)**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   # .venv\Scripts\activate    # Windows
   ```

3. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

## Uso

1. **Ejecutar la aplicación**:
   ```bash
   python main.py
   ```

2. **Navegar por los módulos**:
   - Click en "Abrir" de cada módulo
   - Cada módulo abre en una ventana independiente

## Estructura del Proyecto

```
residencial/
├── requirements.txt          # Dependencias Python
├── config.py                 # Configuración global
├── database.py               # Manejo de base de datos
├── models.py                 # Modelos y validaciones
├── main.py                   # Punto de entrada
├── ui_main.py                # Ventana principal
├── ui_unidades.py            # CRUD Unidades
├── ui_propietarios.py        # CRUD Propietarios
├── ui_residentes.py          # CRUD Residentes
├── ui_contratistas.py        # CRUD Contratistas
├── ui_parqueaderos.py        # CRUD Parqueaderos
└── residencial.db           # Base de datos (se crea automáticamente)
```

## Módulos

### 1. Unidades
Gestión de torres y apartamentos del conjunto residencial.
- Torre (A, B, C, etc.)
- Apartamento (101, 102, etc.)
- Piso
- Tipo (residencial, comercial, mixto)
- Estado (disponible, ocupado, mantenimiento)

### 2. Propietarios
Registro de propietarios vinculados a unidades.
- Nombre completo
- Cédula
- Teléfono
- Email
- Unidad asignada

### 3. Residentes
Control de habitantes del conjunto.
- Nombre completo
- Cédula
- Teléfono
- Tipo (propietario, inquilino, familiar)
- Unidad asignada

### 4. Contratistas
Administración de personal externo y empresas.
- Nombre completo
- Cédula
- Empresa
- Teléfono
- Especialidad
- Fecha de contrato
- Observaciones

### 5. Parqueaderos
Asignación de cupos de estacionamiento.
- Número de parqueadero
- Tipo (cubierto, descubierto)
- Estado (disponible, ocupado, reservado, mantenimiento)
- Unidad asignada
- Placa del vehículo
- Marca
- Color

## Base de Datos

La base de datos SQLite (`residencial.db`) se crea automáticamente al iniciar la aplicación. Contiene las siguientes tablas:

- `unidades`: Torres y apartamentos
- `propietarios`: Registro de propietarios
- `residentes`: Registro de habitantes
- `contratistas`: Personal externo
- `parqueaderos`: Cupos de estacionamiento

### Relaciones

- Propietarios → Unidades (muchos a uno)
- Residentes → Unidades (muchos a uno)
- Parqueaderos → Unidades (muchos a uno)

## Interfaz

- **Tema**: Oscuro con acentos rosados (#e94560)
- **Botones**: Redondeados con efectos hover
- **Fuentes**: Segoe UI
- **Ventanas**: Centradas automáticamente

## Solución de Problemas

### Error: "No se pudo importar customtkinter"
```bash
pip install customtkinter
```

### La base de datos no se crea
Verifique permisos de escritura en el directorio del proyecto.

### Error de codificación
Asegúrese de que los archivos estén guardados en UTF-8.

## Próximas Mejoras

- [ ] Exportar datos a Excel/PDF
- [ ] Copias de seguridad automáticas
- [ ] Módulo de reportes
- [ ] Control de acceso por usuarios
- [ ] Historial de cambios
- [ ] Búsqueda avanzada
- [ ] Estadísticas y gráficos

## Licencia

Este proyecto es de uso libre para fines educativos y de desarrollo.

## Autor

Sistema de Gestión Residencial v1.0

## Support

Para reportar errores o solicitar mejoras, contacte al desarrollador.
