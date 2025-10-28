# Plan de Refactorización del Módulo de Visualización (Enfoque Web)

## Objetivo

El objetivo es refactorizar el paquete `analisis_modal_3d/visualization` para eliminar código duplicado y **adaptar la salida para que sea compatible con una arquitectura web backend-frontend, generando HTML interactivo en lugar de mostrar ventanas de GUI**, introduciendo una clase `BasePlotter` de la que heredarán los plotters específicos.

---

## Checkpoint 1: Crear la Clase `BasePlotter`

**Estado:** Completado.

**Acción:** Crear un nuevo archivo `analisis_modal_3d/visualization/base_plotter.py` que contendrá la clase `BasePlotter`.

**Responsabilidades de `BasePlotter`:**

1. **Inicialización (`__init__`)**:
   - Aceptar un objeto `structure`.
   - Inicializar `pyvista.Plotter` en modo "off-screen": `pv.Plotter(off_screen=True)`.
   - Extraer y almacenar la geometría base (`points`, `lines`).
   - Calcular una escala de referencia (`diag_length`).

2. **Métodos Privados para Lógica Común**:
   - `_setup_plot()`: Configura fondo, ejes, leyenda, título e iluminación.
   - `draw_base_structure()`: Dibuja la malla de la estructura original.
   - `draw_constraints()`: Encapsula la lógica para visualizar las restricciones.
   - `draw_node_labels()`: Añade las etiquetas de los nodos.

3. **Método Público de Exportación**:
   - `export_html_string()`: En lugar de `show()`, este método exporta la escena a una **string HTML** usando el backend `vtkjs` de PyVista. Esta string puede ser enviada por una API al frontend para ser renderizada.

---

## Checkpoint 2: Refactorizar `structure_plotter.py`

**Acción:** Modificar `structure_plotter.py` para que use `BasePlotter`.

1. Crear una clase `StructurePlotter(BasePlotter)`.
2. Su método principal (`plot`) llamará a los métodos de la clase base para dibujar la estructura, restricciones, etc.
3. Añadirá la lógica específica: dibujar nodos resaltados (puntos de medición, masas).
4. Finalmente, llamará y devolverá el resultado de `self.export_html_string()`.

---

## Checkpoint 3: Refactorizar `static_plotter.py`

**Acción:** Convertir `static_plotter.py` en una clase `StaticPlotter(BasePlotter)`.

1. El método `plot(u, ...)` recibirá el vector de desplazamientos `u`.
2. Llamará a los métodos de la clase base para el setup.
3. Implementará su lógica específica: dibujar la malla deformada.
4. Devolverá el resultado de `self.export_html_string()`.

---

## Checkpoint 4: Refactorizar `mode_plotter.py`

**Acción:** Unificar la lógica de visualización modal en una nueva clase `ModePlotter(BasePlotter)`.

1. Crear la clase `ModePlotter(BasePlotter)` en `mode_plotter.py`.
2. Tendrá un método `plot(mode_vector, ...)` que dibuja la forma modal estática y devuelve el HTML a través de `self.export_html_string()`.
3. (Opcional) Un método `animate(...)` podría seguir generando un GIF, que también es un producto compatible con la web.

---

## Checkpoint 5: Limpieza e Integración

**Acción:** Una vez refactorizados los plotters:

1. **Limpiar Código Antiguo:** Eliminar los archivos y funciones redundantes (`plotter.py`, `plotterPyVista.py`).
2. **Actualizar Imports:** Asegurarse de que todo el código que usaba los antiguos plotters ahora importe y utilice las nuevas clases.
3. **Integrar con FastAPI:** Crear o adaptar los endpoints en `main.py` para que:
   - Reciban las peticiones del frontend.
   - Instancien el plotter adecuado (ej. `StaticPlotter`).
   - Llamen al método `plot(...)` correspondiente.
   - Devuelvan el string HTML resultante en una respuesta de la API (ej. `Response(content=html_string, media_type="text/html")`).
