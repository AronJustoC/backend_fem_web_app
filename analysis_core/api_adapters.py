import numpy as np

from .analisis_modal_3d.structures.structure import Structure
from .analisis_modal_3d.structures.node import Node as CoreNode
from .analisis_modal_3d.structures.element import Element as CoreElement
from .analisis_modal_3d.analysis.assembler import assemble_global_matrices
from .analisis_modal_3d.analysis.static import static_analysis


def run_static_analysis(structure_data: dict) -> dict:
    print("Iniciando el proceso de analisis estatico en el adaptador...")
    structure = Structure()

    # --- Inicialización robusta ---
    nodes = structure_data.get('nodes', [])
    materials = structure_data.get('materials', [])
    sections = structure_data.get('sections', [])
    elements = structure_data.get('elements', [])
    constraints = structure_data.get('constraints', [])
    loads = structure_data.get('loads', [])

    if not all([nodes, elements]):
        return {"error": "Los datos de la estructura deben contener 'nodes' y 'elements'."}

    # --- Procesamiento de datos ---
    nodes_map = {n['id']: CoreNode(n['id'], *n['coords']) for n in nodes}
    materials_map = {m['material_id']: m for m in materials}
    sections_map = {s['section_id']: s for s in sections}

    for node in nodes_map.values():
        structure.add_node(node)

    # --- Bucle de Elementos (con indentación corregida) ---
    for elem_data in elements:
        node1 = nodes_map[elem_data['node_ids'][0]]
        node2 = nodes_map[elem_data['node_ids'][1]]
        mat = materials_map[elem_data['material_id']]
        sec = sections_map[elem_data['section_id']]

        element = CoreElement(
            element_id=elem_data['id'],
            node1=node1,
            node2=node2,
            material=mat,
            section=sec
        )
        structure.add_element(element)

    # --- Aplicar Restricciones ---
    for const_data in constraints:
        node = nodes_map[const_data['node_id']]
        structure.add_constraint(node, const_data['constrained_dofs'])

    # --- Ensamblar Matrices y Vector de Fuerzas ---
    K_global, _ = assemble_global_matrices(structure)
    F_global = np.zeros(structure.num_dofs)
    dof_map = {"Fx": 0, "Fy": 1, "Fz": 2, "Mx": 3, "My": 4, "Mz": 5}
    for load_data in loads:
        node = nodes_map[load_data['node_id']]
        for force_type, value in load_data.items():
            if force_type in dof_map:
                dof_index = node.dofs[dof_map[force_type]]
                F_global[dof_index] += value

    # --- Análisis Estático ---
    displacements = static_analysis(K_global, F_global)

    if displacements is None:
        return {"error": "El análisis estático falló. La estructura puede ser inestable."}

    # --- Post-procesar Resultados ---
    results = {
        "displacements": {},
        "element_forces": {},
    }
    for node in structure.nodes:
        node_displacements = displacements[node.dofs]
        results["displacements"][node.id] = {
            'ux': node_displacements[0], 'uy': node_displacements[1], 'uz': node_displacements[2],
            'rx': node_displacements[3], 'ry': node_displacements[4], 'rz': node_displacements[5]
        }

    for element in structure.elements:
        axial_force = element.get_axial_force(displacements)
        results["element_forces"][element.element_id] = {
            'axial_force': axial_force}

    print("Proceso de analisis estatico en el adaptador finalizado.")
    return results
