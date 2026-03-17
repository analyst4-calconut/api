# Fracttal API — Referencia Completa

> **Fuente:** https://api.fracttal.com/reference  
> **Base URL de endpoints:** `https://app.fracttal.com/api`  
> **Formato:** REST / JSON  
> **Extraído con navegador real:** Marzo 2026

---

## Fundamentos

### Arquitectura
- REST sobre HTTPS. Todas las requests y responses son JSON.
- Operaciones: `GET` (leer), `POST` (crear), `PUT` (actualizar), `DELETE` (eliminar)
- **Límite:** 200 requests/minuto. Ante error 429, usar backoff exponencial.
- Todas las fechas que retornan los servicios están en **UTC-0**.
- Paginación por defecto: 100 registros. Usar `start` y `limit` para paginar.
- Formato de fechas en input: `'YYYY-MM-DDTHH:MM:SS-UTC'` ej: `'2016-07-12T20:00:00-03'`

### Autenticación — OAuth 2.0

Header requerido en toda request:
```
Authorization: Bearer {access_token}
Content-Type: application/json
```

**Flujo Authorization Code** — Para actuar en nombre de un usuario específico:
1. Redirigir usuario a la página de autorización de Fracttal API
2. Usuario autentica y da consentimiento → se recibe `authorization_code`
3. Intercambiar `authorization_code` por `access_token`

**Flujo Client Credentials** — Para server-to-server sin intervención del usuario:
- Se generan `client_key` y `client_secret` en la configuración de Fracttal
- Se obtiene `access_token` directamente con esas credenciales

Configurar OAuth: https://help.fracttal.com/hc/en-us/articles/25054474218381-API-Connections

### Códigos de Respuesta HTTP

| Código | Significado |
|--------|-------------|
| 200 | OK — Solicitud exitosa |
| 201 | Created — Recurso creado |
| 400 | Bad Request — Parámetros incorrectos |
| 401 | Unauthorized — Token inválido o expirado |
| 403 | Forbidden — Sin permisos |
| 404 | Not Found — Recurso no encontrado |
| 429 | Too Many Requests — Límite superado |
| 500 | Internal Server Error |

---

## 1. Activos

### GET Consultar activo(s)
```
GET https://app.fracttal.com/api/items/{code}
```
`code` en la URL es opcional — si se omite, retorna todos los activos con filtros via query params.

**Query params:**
| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `code` | Texto | Código del activo |
| `id` | Entero | ID interno del activo en Fracttal |
| `item_type` | Texto | Tipo: `1`=Ubicaciones, `2`=Equipos, `3`=Herramientas, `4`=Repuestos/Suministros, `5`=Digital |
| `location_code` | Texto | Código del activo ubicación padre (retorna sus hijos) |
| `active` | Boolean | Activo o no |
| `available` | Boolean | En servicio o no |
| `field_1` a `field_6` | Texto | Campos dinámicos según tipo de activo |
| `start` | Entero | Registro inicial para paginación (defecto: 0) |
| `limit` | Entero | Cantidad de registros (defecto: 100) |
| `is_tree` | Boolean | `true` retorna todos los descendientes en jerarquía completa |

**Campos dinámicos por tipo de activo:**
| Campo | Ubicaciones | Equipos | Herramientas | Repuestos/Sum. | Digital |
|-------|------------|---------|-------------|----------------|---------|
| field_1 | Nombre | Nombre | Nombre | Nombre | Nombre |
| field_2 | Dirección | Fabricante | Nº de parte | Nº de parte | Fabricante |
| field_3 | Ciudad | Modelo | Fabricante | Fabricante | Nº de serial |
| field_4 | Código Área | Nº serial | Modelo | Modelo | Versión |
| field_5 | Dpto/Región | Otros 1 | Otros 1 | Otros 1 | — |
| field_6 | País | Otros 2 | Otros 2 | Otros 2 | — |

**Response ejemplo:**
```json
{
  "success": true, "message": "200",
  "data": [{
    "id": 28859188, "active": true, "code": "PPC.T.CA8.006",
    "description": "Cadena de sujeción { PPC.T.CA8.006 }",
    "id_type_item": 4,
    "field_1": "Cadena de sujeción de 3/8 G8 de 8m",
    "items_types_description": "SPARE_PARTS_AND_SUPPLIES",
    "units_description": "UND", "units_code": "UND",
    "available": true, "item_url": "https://apps.fracttal.com/#inventories/28859188",
    "id_company": 1190, "location_code": "LOC01"
  }],
  "total": 1
}
```

---

### POST Crear un activo
```
POST https://app.fracttal.com/api/items/
```

**Body params generales:**
| Parámetro | Tipo | Requerido | Descripción |
|-----------|------|-----------|-------------|
| `code` | Texto | **Sí** | Código del activo |
| `id_type_item` | Entero | **Sí** | `1`=Ubicación, `2`=Equipo, `3`=Herramienta, `4`=Repuesto, `5`=Digital |
| `field_1` | Texto | **Sí** | Nombre del activo |
| `field_2`–`field_6` | Texto | Opcional | Campos según tipo (ver tabla) |
| `active` | Boolean | Opcional | Activo (defecto: true) |
| `barcode` | Texto | Opcional | Código de barras |
| `notes` | Texto | Opcional | Notas |
| `group` | Texto | Opcional | Tipo |
| `group_1` | Texto | Opcional | Clasificación 1 |
| `group_2` | Texto | Opcional | Clasificación 2 |
| `id_priority` | Entero | Opcional | `1`=Muy Alta, `2`=Alta, `3`=Medio, `4`=Baja, `5`=Muy baja |
| `code_parent_location` | Texto | Opcional | Código de ubicación padre |
| `latitude` / `longitud` | Texto | Opcional | Coordenadas |
| `unit_code` | Texto | **Sí si es Herramienta o Repuesto** | Código de unidad |
| `unit_description` | Texto | **Sí si es Herramienta o Repuesto** | Descripción unidad |
| `visible_to_all` | Boolean | Opcional | Visible para toda la compañía |
| `purchase_date` | Texto | Opcional | Fecha compra (formato ISO) |
| `total_cost` | Texto | Opcional | Costo total |
| `costs_center` | Texto | Opcional | Centro de costos |
| `id_custom_field_group` | Entero | Opcional | Grupo de campos personalizados |
| `hours_average_daily_use` | Entero | Opcional | Segundos de uso diario (0–86400) |
| `is_serial_control` | Boolean | Opcional | Controlado por serial |

> **Nota:** No enviar campos opcionales vacíos (`"campo": " "`). Usar `null` o no incluirlos.

**Body ejemplo (Herramienta):**
```json
{
  "id_type_item": 3,
  "code": "EQM032",
  "field_1": "Destornillador",
  "active": "true",
  "is_serial_control": false,
  "unit_code": "123",
  "unit_description": "Unidad"
}
```

---

### GET Consultar gestión documental de un activo
```
GET https://app.fracttal.com/api/items_document_management/{code}
```
**Query params:** `code`, `item_type`, `start`, `limit`

**Response campos:** `name`, `description`, `groups_attached_description`, `version`, `valid_from`, `valid_through`, `author`, `code_iso`, `is_warranty`, `status`, `item_code`

---

### GET Consultar historial fuera de servicio
```
GET https://app.fracttal.com/api/items_availability/{code}
```
**Query params:** `code`, `since`, `until`, `type_date` (`Creation_date`|`Initial_date`|`Final_date`), `start`, `limit`

**Response campos:** `id`, `description`, `code`, `creation_date`, `initial_date`, `final_date`, `out_of_service_sec` (segundos), `active`, `parent_description`

---

### GET Consultar historial de localizaciones
```
GET https://app.fracttal.com/api/items_locations/{code}
```
**Query params:** `code`, `since`, `until`, `start`, `limit`

**Response campos:** `id`, `description`, `code`, `source` (localización inicial), `destination` (localización final), `date`, `personnel_description`, `id_item_source`, `id_item_destination`

---

### PUT Actualizar un activo
```
PUT https://app.fracttal.com/api/items/{code}
```
Body: mismos campos opcionales que POST.

### PUT Actualizar campos personalizados de activos
```
PUT https://app.fracttal.com/api/items_custom_fields/{code}
```

### PUT Asociar activo a plan de tareas
```
PUT https://app.fracttal.com/api/items_group_tasks/{code}
```

### PUT Asociar tercero a un activo
```
PUT https://app.fracttal.com/api/items_third_parties/{code}
```

### POST Asociar activos equivalentes
```
POST https://app.fracttal.com/api/items_equivalent/{code}
```

### POST Crear documentos y asociarlos a un activo
```
POST https://app.fracttal.com/api/items_document_management/{code}
```

---

## 2. Órdenes de Trabajo (OTs)

### GET Consultar tareas en OTs
```
GET https://app.fracttal.com/api/work_orders/{folio}
```
`folio` en la URL es opcional.

**Query params:**
| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `folio` | Texto | Id de la OT (ej: `OT-29050`) |
| `ot_status` | Texto | `1`=Proceso, `2`=Revisión, `3`=Finalizada, `4`=Cancelada |
| `code_asset` | Texto | Código del activo |
| `since` / `until` | Texto | Rango de fechas |
| `type_date` | Texto | `creation_date` (defecto), `date_maintenance`, `cal_date_maintenance`, `initial_date`, `final_date`, `review_date`, `wo_final_date` |
| `code_location` | Texto | Código de ubicación |
| `id_work_order_task` | Entero | Id de la tarea en la OT |
| `start` / `limit` | Entero | Paginación |
| `include_signature` | Boolean | Incluir firmas en base64 (defecto: false) |
| `task_note` | Texto | Filtrar por notas |
| `id_items_availability` | Entero | Filtrar por fuera de servicio |

**Campos clave del response:**
`id_work_order`, `wo_folio`, `creation_date`, `id_status_work_order` (1-4), `done`, `description`, `code` (activo), `stop_assets`, `stop_assets_sec`, `tasks_log_task_type_main`, `parent_description`, `trigger_description`, `resources_hours`, `resources_inventory`, `resources_human_resources`, `resources_services`, `date_maintenance`, `cal_date_maintenance`, `total_cost_task`, `rating`, `priorities_description`, `id_status_work_order_task` (0=Sin iniciar, 1=En progreso, 2=Pausada, 3=Finalizada), `labels` (array con color, description), `annotations`

---

### POST Crear una orden de trabajo
```
POST https://app.fracttal.com/api/work_orders/
```
> ⚠️ Este endpoint forma parte del **add-on APIs Avanzadas**.

**Tipo 1 — Desde tareas pendientes:**
```json
{
  "type": 1,
  "responsible_code": "7809097-2",
  "account_code": "7845123",
  "tasks_todo": [
    {"tasks_todo_id": 1600093},
    {"tasks_todo_id": 1087}
  ]
}
```

**Tipo 2 — Tarea no planificada:**
```json
{
  "type": 2,
  "item_code": "EQM032",
  "responsible_code": "RH-002",
  "account_code": "RH-002",
  "requested_by": "Nombre Solicitante",
  "task_descripcion": "Descripción (máx 200 chars)",
  "task_type_main": "Correctiva"
}
```

**Tipo 3 — Tarea no planificada con info de evento:**
```json
{
  "type": 3,
  "item_code": "118",
  "responsible_code": "32322",
  "account_code": "25198772-2",
  "requested_by": "Fracttal SPA",
  "id_task": 86,
  "tasks_triggers_id": 27,
  "id_group_task": 1,
  "task_type_main": "Correctiva"
}
```

**Tipo 4 — Desde evento:**
```json
{
  "type": 4,
  "responsible_code": "SV-CODE",
  "account_code": "SV-CODE",
  "item_code": "F1_1190-ASST-CODE",
  "id_group_task": 277312,
  "id_task": 14011472,
  "task_trigger_id": 14011472,
  "date_maintenance": "2016-07-12T20:00:00-03",
  "note": "Nota opcional"
}
```

**Desde solicitud de trabajo:** igual que Tipo 2, añadir `"id_request": 1827`

**Response:**
```json
{
  "success": true, "message": "200",
  "data": {
    "wo_folio": "OT-2420",
    "id_status_work_order": 1,
    "responsible": "Nombre Responsable",
    "responsible_code": "RH-002",
    "date_created": "2023-11-10T20:44:59+00:00",
    "created_by": "Creador"
  }
}
```

---

### PUT Actualizar el status de una OT
```
PUT https://app.fracttal.com/api/work_order_change_status/{wo_folio}
```
**Body:**
```json
{
  "id_status_work_order": 2,
  "user_code": "CATA01"
}
```
`id_status_work_order`: `1`=En proceso, `2`=Revisión (solo estos dos disponibles en esta API)

**Response:** `{ "wo_folio": "OT-2172", "id_status_work_order": 2 }`

---

### PUT Cancelar OT
```
PUT https://app.fracttal.com/api/work_orders/{wo_folio}/cancel
```

### PUT Actualizar tarea dentro de OT
```
PUT https://app.fracttal.com/api/work_orders_tasks/{id_work_order_task}
```

### PUT Actualizar nota de una OT
```
PUT https://app.fracttal.com/api/work_orders/{wo_folio}/note
```

### PUT Actualizar responsable de una OT
```
PUT https://app.fracttal.com/api/work_orders/{wo_folio}/responsible
```

### PUT Actualizar anotaciones de una OT
```
PUT https://app.fracttal.com/api/work_orders/{wo_folio}/annotations
```
Body: `{ "id_wo_related": "string", "code_wo_related": "string", "wo_related_status": "string" }`

### PUT Actualizar etiquetas de una OT
```
PUT https://app.fracttal.com/api/work_orders/{wo_folio}/labels
```

### GET Consultar URL de OTs compartidas
```
GET https://app.fracttal.com/api/work_orders/{wo_folio}/shared_url
```

### GET Consultar adjuntos de la OT
```
GET https://app.fracttal.com/api/work_orders/{wo_folio}/attachments
```

### GET Consultar recursos de las tareas
```
GET https://app.fracttal.com/api/work_orders/{wo_folio}/task_resources
```

### GET Consultar tiempos de ejecución en OTs
```
GET https://app.fracttal.com/api/work_orders/{wo_folio}/execution_times
```

### GET Consultar requisiciones de material de una OT
```
GET https://app.fracttal.com/api/work_orders/{wo_folio}/material_requisitions
```

### GET Consultar subtareas de OT
```
GET https://app.fracttal.com/api/work_orders/{wo_folio}/subtasks
```

### POST Crear recursos inventario catalogados en OT
```
POST https://app.fracttal.com/api/work_orders/{wo_folio}/inventory_resources/cataloged
```

### POST Crear recursos RRHH catalogados en OT
```
POST https://app.fracttal.com/api/work_orders/{wo_folio}/human_resources/cataloged
```

### POST Crear recursos servicio catalogados en OT
```
POST https://app.fracttal.com/api/work_orders/{wo_folio}/service_resources/cataloged
```

### POST Adjunto en tarea de OT
```
POST https://app.fracttal.com/api/work_orders/{wo_folio}/tasks/{task_id}/attachments
```

### DELETE Eliminar recurso de una OT
```
DELETE https://app.fracttal.com/api/work_orders/{wo_folio}/resources/{resource_id}
```

---

## 3. Tareas

### GET Consultar tareas pendientes
```
GET https://app.fracttal.com/api/tasks_todo/
```
**Query params:** `since`, `until` (defecto: 1 mes), `code_location`, `start`, `limit`

**Response campos clave:** `id` (tasks_todo_id — usar para crear OTs), `id_task`, `code`, `description`, `date_maintenance`, `cal_date_maintenance`, `trigger_description`, `delay` (segundos de retraso), `duration`, `tasks_types_main_description`, `priorities_description`, `num_resources`, `requested_by`, `id_request`

**Response ejemplo:**
```json
{
  "id": 1163,
  "id_task": 986,
  "code": "AMCO-01",
  "description": "Manto vehículo",
  "date_maintenance": "2021-08-26T05:00:00+00:00",
  "trigger_description": "DATE$EVERY$5$MONTHS",
  "delay": 77,
  "duration": 600,
  "tasks_types_main_description": "Mantenimiento"
}
```

### GET Consultar planes de tareas
```
GET https://app.fracttal.com/api/group_tasks/
```

### GET Consultar tareas
```
GET https://app.fracttal.com/api/tasks/
```

### GET Consultar activadores de las tareas
```
GET https://app.fracttal.com/api/tasks_triggers/
```
Retorna `id` del trigger — necesario para crear OTs de tipo 3 y 4.

### GET Consultar subtareas de las tareas
```
GET https://app.fracttal.com/api/tasks_subtasks/
```

### GET Consultar iteraciones de tareas
```
GET https://app.fracttal.com/api/tasks_iterations/
```

### GET Consultar recursos tipo inventario de tareas
```
GET https://app.fracttal.com/api/tasks_resources_inventory/
```

### GET Consultar recursos tipo servicio de tareas
```
GET https://app.fracttal.com/api/tasks_resources_services/
```

### GET Consultar recursos tipo humano de tareas
```
GET https://app.fracttal.com/api/tasks_resources_human/
```

### GET Consultar causas de reprogramación de una tarea
```
GET https://app.fracttal.com/api/tasks_rescheduling_causes/{id}
```

### POST Crear tarea no planificada
```
POST https://app.fracttal.com/api/tasks_unscheduled/
```

### POST Crear tarea pendiente desde solicitud de trabajo
```
POST https://app.fracttal.com/api/tasks_todo_from_request/
```

### PUT Reprogramar tareas pendientes
```
PUT https://app.fracttal.com/api/tasks_todo/{id}/reschedule
```

---

## 4. Solicitudes de Trabajo

### GET Consultar solicitudes de trabajo
```
GET https://app.fracttal.com/api/work_requests/{code}
```
`code` = `id_code` de la solicitud (opcional).

**Query params:**
| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `since` / `until` | Texto | Rango de fechas |
| `type_date` | Texto | `date` (creación, defecto), `date_incident`, `date_solution` |
| `id_status` | Texto | `1`=Abierto, `2`=En proceso, `3`=SO en proceso, `4`=Resuelto sin OT, `5`=Cancelado, `6`=Resuelto con OT, `7`=Esperando OT, `8`=OT en revisión, `9`=OT cancelado, `10`=Esperando otro OT, `11`=Eliminado de pendientes, `12`=Rechazado, `13`=Portal de Invitados |
| `identifier` | Texto | Referencia |
| `start` / `limit` | Entero | Paginación |

**Response campos:** `id_code`, `date`, `is_urgent`, `description`, `observation`, `date_solution`, `date_incident`, `types_description`, `items_description`, `id_status`, `accounts_name`, `wo_folio`, `requested_by`, `parent_description`, `identifier`, `geolocation`

---

### POST Crear una nueva solicitud de trabajo
```
POST https://app.fracttal.com/api/work_requests/
```
**Body:**
| Parámetro | Tipo | Requerido | Descripción |
|-----------|------|-----------|-------------|
| `code` | Texto | Opcional | Código del activo |
| `user_code` | Texto | **Sí** | Código del recurso humano que registra |
| `description` | Texto | **Sí** | Título (máx 200 chars) |
| `observation` | Texto | Opcional | Descripción detallada |
| `date_incident` | Texto | **Sí** | Fecha del incidente (formato ISO) |
| `requested_by` | Texto | **Sí** | Nombre del solicitante (máx 200 chars) |
| `is_urgent` | Boolean | **Sí** | Urgente o no |
| `identifier` | Texto | Opcional | Referencia (máx 200 chars) |
| `types_description` | Texto | Opcional | Grupo |
| `types_1_description` | Texto | Opcional | Clasificación 1 |
| `types_2_description` | Texto | Opcional | Clasificación 2 |
| `key_words_descriptions` | Array | Opcional | Palabras clave |
| `user_type` | Texto | **Sí** | `HUMAN_RESOURCES` o `THIRD_PARTIES` |
| `third_party_code` | Texto | Sí si `user_type=THIRD_PARTIES` | Código del tercero |
| `contact_name` | Texto | Sí si `user_type=THIRD_PARTIES` | Nombre del contacto |

**Body ejemplo:**
```json
{
  "code": "MTX-001",
  "description": "Falla en compresor",
  "observation": "Ruido extraño al arrancar",
  "date_incident": "2024-11-13T07:00:00-05",
  "requested_by": "Juan Pérez",
  "is_urgent": false,
  "types_description": "Maquinaria",
  "user_code": "JPEREZ01",
  "user_type": "HUMAN_RESOURCES"
}
```

### PUT Actualizar estado de una solicitud
```
PUT https://app.fracttal.com/api/work_requests/{id}/status
```

### PUT Actualizar datos de una solicitud de trabajo
```
PUT https://app.fracttal.com/api/work_requests/{id}
```

### GET Consultar cambios de estados de solicitudes
```
GET https://app.fracttal.com/api/work_requests/{id}/status_changes
```

### GET Consultar adjuntos de solicitudes de trabajo
```
GET https://app.fracttal.com/api/work_requests/{id}/attachments
```

---

## 5. Medidores

### GET Consultar medidores
```
GET https://app.fracttal.com/api/meters/
```

### GET Consulta avanzada de medidores
```
GET https://app.fracttal.com/api/meters/advanced
```

### GET Consultar lecturas de un medidor
```
GET https://app.fracttal.com/api/meter_reading/{code}
```

### POST Crear medidores
```
POST https://app.fracttal.com/api/meters/
```

### PUT Insertar lectura en un medidor
```
PUT https://app.fracttal.com/api/meter_reading/{code}
```
`code` = código del activo que tiene asociado el medidor.

**Body:**
| Parámetro | Tipo | Requerido | Descripción |
|-----------|------|-----------|-------------|
| `date` | Texto | **Sí** | Fecha lectura. Formato: `'YYYY-MM-DDTHH:MM:SS-UTC'` |
| `value` | Real | **Sí** | Valor de la lectura |
| `serial` | Texto | **Sí** | Serial del medidor (único) |
| `is_historical` | Boolean | No | Lectura histórica (defecto: `false`) |

**Body ejemplo:**
```json
{
  "date": "2016-12-07T20:00:00-03",
  "value": 2050,
  "serial": "112",
  "is_historical": true
}
```

**Response:**
```json
{
  "success": true, "message": "200",
  "data": {
    "meter": {
      "counter_offset_value": 2011,
      "counter_value": 4061,
      "max_value": null, "min_value": null,
      "monthly_average_data": 62,
      "last_data": {
        "date": "2016-12-07T00:00:00+00:00",
        "value": 2050,
        "accumulated_value": 4061
      }
    },
    "tasks": [{"task": "TAREA ANUAL DE MANTENIMIENTO"}]
  }
}
```

---

## 6. Compañía

### GET Consultar cuentas de usuarios
```
GET https://app.fracttal.com/api/users/
```

### GET Valor hora ordinaria
```
GET https://app.fracttal.com/api/ordinary_hour_value/
```

### GET Consultar centros de costo
```
GET https://app.fracttal.com/api/cost_centers/
```

### GET Consultar log de transacciones
```
GET https://app.fracttal.com/api/transaction_log/
```

### POST Crear valor hora ordinaria
```
POST https://app.fracttal.com/api/ordinary_hour_value/
```

### POST Crear centros de costo
```
POST https://app.fracttal.com/api/cost_centers/
```

### POST Crear cuentas de usuarios
```
POST https://app.fracttal.com/api/users/
```

### POST Crear un servicio
```
POST https://app.fracttal.com/api/service_types/
```

### PUT Actualizar centros de costo
```
PUT https://app.fracttal.com/api/cost_centers/{id}
```

### PUT Actualizar valor hora ordinaria
```
PUT https://app.fracttal.com/api/ordinary_hour_value/{id}
```

### PUT Actualizar cuentas de usuarios
```
PUT https://app.fracttal.com/api/users/{id}
```

---

## 7. Recursos Humanos

### GET Consultar recursos humanos
```
GET https://app.fracttal.com/api/human_resources/
```

### GET Consultar gestión documental de RRHH
```
GET https://app.fracttal.com/api/human_resources_document_management/
```

### GET Consultar campos personalizados de RRHH
```
GET https://app.fracttal.com/api/human_resources_custom_fields/
```

### POST Crear un recurso humano
```
POST https://app.fracttal.com/api/human_resources/
```

### POST Crear documentos y asociarlos a RRHH
```
POST https://app.fracttal.com/api/human_resources_document_management/{id}
```

### POST Crear horarios en catálogo auxiliar de RRHH
```
POST https://app.fracttal.com/api/human_resources_schedules/
```

### PUT Actualizar un recurso humano
```
PUT https://app.fracttal.com/api/human_resources/{id}
```

### PUT Actualizar horarios de un recurso humano
```
PUT https://app.fracttal.com/api/human_resources/{id}/schedules
```

---

## 8. Terceros

### GET Consultar terceros
```
GET https://app.fracttal.com/api/third_parties/
```

### GET Consultar gestión documental de un tercero
```
GET https://app.fracttal.com/api/third_parties_document_management/
```

### GET Consultar contactos de terceros
```
GET https://app.fracttal.com/api/third_parties_contacts/
```

### GET Consultar servicios de terceros
```
GET https://app.fracttal.com/api/third_parties_services/
```

### POST Crear un tercero
```
POST https://app.fracttal.com/api/third_parties/
```

### POST Crear servicio a un tercero
```
POST https://app.fracttal.com/api/third_parties/{id}/services
```

### POST Crear contacto asociado a un tercero
```
POST https://app.fracttal.com/api/third_parties/{id}/contacts
```

### PUT Actualizar un tercero
```
PUT https://app.fracttal.com/api/third_parties/{id}
```

### PUT Actualizar servicio a un tercero
```
PUT https://app.fracttal.com/api/third_parties/{id}/services/{service_id}
```

---

## 9. Almacenes

### GET Consultar almacén
```
GET https://app.fracttal.com/api/warehouses/
```

### GET Consultar detalles de movimientos
```
GET https://app.fracttal.com/api/warehouses_movement_details/
```

### GET Consultar órdenes de compra
```
GET https://app.fracttal.com/api/purchase_orders/
```

### GET Consultar repuesto de un almacén
```
GET https://app.fracttal.com/api/warehouses/{id}/spare_parts/
```

### GET Consultar movimientos de entrada
```
GET https://app.fracttal.com/api/warehouses_inbound/
```

### GET Consultar movimientos de salida
```
GET https://app.fracttal.com/api/warehouses_outbound/
```

### GET Consultar existencias de un almacén
```
GET https://app.fracttal.com/api/warehouses/{id}/stock/
```

### POST Crear un almacén
```
POST https://app.fracttal.com/api/warehouses/
```

### POST Asociar repuesto a un almacén
```
POST https://app.fracttal.com/api/warehouses/{id}/spare_parts/
```

### POST Crear órdenes de compra
```
POST https://app.fracttal.com/api/purchase_orders/
```

### POST Crear salida de almacén
```
POST https://app.fracttal.com/api/warehouses_outbound/
```

### POST Crear entrada a un almacén
```
POST https://app.fracttal.com/api/warehouses_inbound/
```

### POST Crear activo y asociarlo a un almacén
```
POST https://app.fracttal.com/api/warehouses/{id}/assets/
```

### PUT Actualizar almacén
```
PUT https://app.fracttal.com/api/warehouses/{id}
```

### PUT Actualizar repuesto de un almacén
```
PUT https://app.fracttal.com/api/warehouses/{id}/spare_parts/{part_id}
```

### PUT Actualizar orden de compra
```
PUT https://app.fracttal.com/api/purchase_orders/{id}
```

### PUT Ajuste de inventario
```
PUT https://app.fracttal.com/api/warehouses/{id}/inventory_adjustment
```

### DELETE Eliminar un item
```
DELETE https://app.fracttal.com/api/warehouses/{id}/items/{item_id}
```

---

## 10. Presupuesto

### GET Consultar presupuesto
```
GET https://app.fracttal.com/api/budget/
```

### PUT Aprobar / Cancelar presupuesto
```
PUT https://app.fracttal.com/api/budget/{id}/status
```

---

## 11. Solicitudes de Material

### GET Consultar solicitudes de material
```
GET https://app.fracttal.com/api/material_requests/
```

### PUT Actualizar una solicitud de material
```
PUT https://app.fracttal.com/api/material_requests/{id}
```

---

## Notas Importantes para Agentes

1. **El campo `id` de tareas pendientes** (`tasks_todo_id`) es el que se necesita para crear OTs de Tipo 1. Obtenerlo con `GET /tasks_todo/`.
2. **Para OTs de Tipo 3 y 4** se necesita `id_task`, `tasks_triggers_id` e `id_group_task`. Obtenerlos con `GET /tasks_triggers/`.
3. **Solicitudes → OT:** La solicitud debe estar activa y no asociada a otra OT. Usar `id_request` (campo `id_code` en la respuesta de solicitudes).
4. **Paginación:** Siempre verificar el campo `total` en la respuesta. Si `total > 100`, usar `?start=100&limit=100` para la segunda página.
5. **Fechas:** Todas las fechas de respuesta son UTC-0. Las fechas de input requieren zona horaria: `2016-07-12T20:00:00-03`.
6. **APIs Avanzadas:** `POST /work_orders/` (crear OT) es parte del add-on de pago "APIs Avanzadas".
7. **Base URL correcta:** `https://app.fracttal.com/api` (no `api.fracttal.com`).
8. **Tipos de activo:** 1=Ubicaciones, 2=Equipos, 3=Herramientas, 4=Repuestos/Suministros, 5=Digital.
9. **Estados OT:** 1=En Proceso, 2=En Revisión, 3=Finalizada, 4=Cancelada.

---

## Recursos

- Documentación oficial (interactiva): https://api.fracttal.com/reference
- Help Center: https://help.fracttal.com/hc/en-us/sections/25726332995469-API-Documentation
- APIs Avanzadas (add-on): https://help.fracttal.com/hc/en-us/articles/25054645108877-Advanced-APIs
- Configurar OAuth: https://help.fracttal.com/hc/en-us/articles/25054474218381-API-Connections
