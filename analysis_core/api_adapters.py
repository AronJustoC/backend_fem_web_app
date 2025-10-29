import numpy as np

from .analisis_modal_3d.structures.structure import Structure
from .analisis_modal_3d.structures.node import Node as CoreNode
from .analisis_modal_3d.structures.element import Element as CoreElement
from .analisis_modal_3d.analysis.assembler import assemble_global_matrices
from .analisis_modal_3d.analysis.static import static_analysis


def run_static_analysis(structure_data: dict) -> dict:
    try:
        print("Iniciando el proceso de analisis estatico en el adaptador...")
        structure = Structure()

        # --- Inicialización robusta ---
        nodes = structure_data.get('nodes', [])
        materials = structure_data.get('materials', [])
        sections = structure_data.get('sections', [])
        elements = structure_data.get('elements', [])
        restraints = structure_data.get('restraints', {})
        loads = structure_data.get('loads', [])

        print(f"DEBUG: Contenido de 'loads' al inicio del adaptador: {loads}")

        if not all([nodes, elements]):
            return {"error": "Los datos de la estructura deben contener 'nodes' y 'elements'."}

        # --- Procesamiento de datos ---
        nodes_map = {n['id']: CoreNode(n['id'], *n['coords']) for n in nodes}
        materials_map = {m['id']: m for m in materials}
        sections_map = {s['id']: s for s in sections}

        for node in nodes_map.values():
            structure.add_node(node)

        # --- Bucle de Elementos ---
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
        for node_id_str, constrained_dofs in restraints.items():
            node_id = int(node_id_str)
            if node_id in nodes_map:
                node = nodes_map[node_id]
                if constrained_dofs:
                    structure.add_constraint(node, constrained_dofs)

        # --- Ensamblar Matrices y Vector de Fuerzas ---
        K_global, _ = assemble_global_matrices(structure)
        F_global = np.zeros(structure.num_dofs, dtype=np.float64)
        dof_map = {"fx": 0, "fy": 1, "fz": 2, "mx": 3, "my": 4, "mz": 5}
        for load_data in loads:
            print(f"DEBUG: Tipo de load_data: {
                  type(load_data)}, Contenido: {load_data}")
            print(f"DEBUG: Tipo de load_data.items(): {
                  type(load_data.items())}, Contenido: {load_data.items()}")
            node = nodes_map[load_data['node_id']]
            print(f"DEBUG: Procesando carga para nodo ID: {
                  load_data['node_id']}, DOFs del nodo: {node.dofs}")
            for force_type, value in load_data.items():
                print(
                    f"DEBUG: Dentro del bucle interno - force_type: {force_type}, value: {value}")
                if force_type in dof_map:
                    dof_index = node.dofs[dof_map[force_type]]
                    print(f"DEBUG: Aplicando {force_type}={
                          value} en dof_global_index: {dof_index}")
                    F_global[dof_index] += value
                    print(f"DEBUG: F_global[{dof_index}] después de añadir {
                          value}: {F_global[dof_index]}")

        print(f"DEBUG: F_global antes del análisis: {F_global}")
        print(f"DEBUG: K_global shape: {K_global.shape}")
        # print(f"DEBUG: K_global diagonal: {K_global.diagonal()}") # Puede ser muy largo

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
            node_displacements = displacements[node.dofs].tolist()
            results["displacements"][node.id] = node_displacements

        for element in structure.elements:
            axial_force = element.get_axial_force(displacements)
            results["element_forces"][element.element_id] = [axial_force]

        print("Proceso de analisis estatico en el adaptador finalizado.")
        return results

    except Exception as e:
        # Si cualquier cosa falla, capturamos el error y lo devolvemos
        return {"error": f"Error fatal en el nucleo de analisis: {str(e)}"}
