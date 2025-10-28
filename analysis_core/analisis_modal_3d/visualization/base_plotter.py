"""
Modulo que define la clase BasePlotter para la
visualizacion de estructuras
"""
import pyvista as pv
import numpy as np

from analisis_modal_3d.structures.structure import Structure


class BasePlotter:
    def __init__(self, structure: Structure, title="Visualización de Estructura"):
        self.structure = structure
        self.title = title
        self.plotter: pv.Plotter = pv.Plotter(
            off_screen=True, window_size=[1000, 800])
        self.points = np.array([node.coords for node in self.structure.nodes])
        index_map = {node: idx for idx,
                     node in enumerate(self.structure.nodes)}
        self.lines = np.array([
            [2, index_map[e.nodes[0]], index_map[e.nodes[1]]]
            for e in self.structure.elements
        ])
        self.mesh = pv.PolyData(self.points, lines=self.lines)
        bounds = self.mesh.bounds
        self.diag_length = np.sqrt(
            (bounds[1]-bounds[0])**2 +
            (bounds[3]-bounds[2])**2 +
            (bounds[5]-bounds[4])**2)
        if self.diag_length == 0:
            self.diag_length = 1.0
        self._setup_plot()

    def _setup_plot(self):
        """Configura los elementos basicos del plotter"""
        self.plotter.set_background("white")  # type: ignore
        self.plotter.add_text(
            self.title, position="upper_edge", color="black", font_size=14, font="arial")
        self.plotter.enable_lightkit()

    def draw_constrains(self):
        """Dibuja los simbolos para las restricciones de la estructura"""
        if not self.structure.constraints:
            return
        symboy_scale = self.diag_length*0.025
        offset_val = symboy_scale*1.2
        added_labels = set()

        for node_index, dofs in self.structure.constraints.items():
            pos = self.points[node_index]
            is_str_dof = any(isinstance(d, str) for d in dofs)
            if is_str_dof:
                dof_map = {'ux': 0, 'uy': 1, 'uz': 2,
                           'rx': 3, 'ry': 4, 'rz': 5}
                constrained_indices = {dof_map[d]
                                       for d in dofs if d in dof_map}
            else:
                constrained_indices = set(dofs)
            constrained_trans = [i in constrained_indices for i in range(3)]
            num_constrained = sum(constrained_trans)

            if num_constrained == 3:
                label = "Articulado"
                center = pos - np.array([0, 0, offset_val])
                symbol = pv.Cone(center=center, direction=[
                                 0, 0, 1], height=symboy_scale*1.5, radius=symboy_scale, resolution=4)
                if label not in added_labels:
                    self.plotter.add_mesh(symbol, color="#0073e6", label=label)
                    added_labels.add(label)
                else:
                    self.plotter.add_mesh(symbol, color="#0073e6")
            elif num_constrained == 2:
                label = "Deslizante"
                center = pos - np.array([0, 0, offset_val])
                free_axis_idx = constrained_trans.index(False)

                cyl_direction = np.zeros(3)
