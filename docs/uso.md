# Uso

[← Volver al README](../README.md) · [Instalación](instalacion.md)

## Ejecutar el agente

Con el entorno virtual activado y `.env` configurado:

```bash
python restaurant_agent.py
```

Al iniciar verás el estado de la API key (enmascarada) y podrás escribir comandos en la consola.

## Ejemplos de comandos

### Control de horarios

```
👤 Abre el restaurante La Bella Italia
👤 Cierra Sushi Zen
👤 Cambia el horario de La Bella Italia de 10:00 a 23:30
```

### Gestión de productos

```
👤 Deshabilita la Pizza Margherita
👤 Habilita el Sashimi Salmón
👤 Desactiva todos los productos de Sushi Zen
```

### Consultas de estado

```
👤 ¿Cuál es el estado de los restaurantes?
👤 Muéstrame los productos disponibles
👤 ¿Qué productos tiene La Bella Italia?
```

### Salir

```
👤 salir
👤 quit
```

## Casos de uso típicos

1. **Gestión de crisis**: cerrar restaurantes rápidamente
2. **Horarios especiales**: ajustar horarios en festivos
3. **Control de inventario**: deshabilitar productos agotados
4. **Monitoreo**: consultar el estado general del negocio
5. **Automatización**: base para integrar con POS o inventario

## Más información

- Datos y funciones internas: [Arquitectura](arquitectura.md)
- Errores al ejecutar: [Solución de problemas](solucion-problemas.md)
