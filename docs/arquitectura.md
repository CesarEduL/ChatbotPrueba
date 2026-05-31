# Arquitectura

[← Volver al README](../README.md) · [Uso](uso.md) · [Desarrollo](desarrollo.md)

## Componentes principales

| Componente | Descripción |
|------------|-------------|
| `RestaurantAgent` | Clase principal: conversación, function calls y estado |
| **Function Calls** | OpenAI interpreta el mensaje y ejecuta funciones definidas |
| **Base de datos simulada** | Diccionarios en memoria con restaurantes y productos |

## Restaurantes predefinidos

| ID | Nombre | Horario por defecto |
|----|--------|---------------------|
| rest_001 | La Bella Italia | 11:00 – 22:00 |
| rest_002 | Sushi Zen | 18:00 – 23:30 |

## Productos predefinidos

| ID | Producto | Restaurante | Precio |
|----|----------|-------------|--------|
| prod_001 | Pizza Margherita | La Bella Italia | S/. 25.90 |
| prod_002 | Pasta Carbonara | La Bella Italia | S/. 22.50 |
| prod_003 | Sushi Roll California | Sushi Zen | S/. 35.00 |
| prod_004 | Sashimi Salmón | Sushi Zen | S/. 42.00 |

## Funciones disponibles (tools)

### 1. `toggle_restaurant_hours`

Controla estado y horarios de un restaurante.

- **Parámetros**: `restaurant_id`, `action`, `opening_time`, `closing_time`
- **Acciones**: `open`, `close`, `set_schedule`

### 2. `toggle_product_availability`

Habilita o deshabilita productos del menú.

- **Parámetros**: `product_id`, `action`
- **Acciones**: `enable`, `disable`

### 3. `get_restaurant_status`

Consulta el estado de uno o todos los restaurantes.

- **Parámetros**: `restaurant_id` (opcional)

### 4. `get_products_status`

Lista productos y su disponibilidad.

- **Parámetros**: `restaurant_id` (opcional, para filtrar)

## Flujo simplificado

```mermaid
flowchart LR
    A[Usuario] --> B[RestaurantAgent]
    B --> C[OpenAI API]
    C --> D{Function call?}
    D -->|Sí| E[Ejecutar función]
    E --> F[Estado en memoria]
    F --> B
    D -->|No| G[Respuesta en texto]
    G --> A
```

## Personalización

Para ampliar restaurantes o productos, edita las estructuras en `restaurant_agent.py` (método `__init__`). Detalles en [Desarrollo](desarrollo.md).
