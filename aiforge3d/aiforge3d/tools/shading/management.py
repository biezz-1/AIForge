import bpy 
from typing import Dict ,Any 

_shader_trees ={}
_next_tree_id =1 

def inspect_shader_tree_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    shader_tree_id =arguments ['shader_tree_id']

    if shader_tree_id not in _shader_trees :
        return {"status":"error","result":f"Shader tree {shader_tree_id} not found"}

    material =_shader_trees [shader_tree_id ]
    if not material or not material .node_tree :
        return {"status":"error","result":f"Material or node tree no longer exists"}

    tree =material .node_tree 
    nodes_info =[]

    for node in tree .nodes :
        node_info =f"[{node.name}] {node.bl_idname}"
        if hasattr (node ,'inputs'):
            inputs =[f"{inp.name}"for inp in node .inputs if not inp .is_linked ]
            if inputs :
                node_info +=f" | Inputs: {', '.join(inputs)}"
        if hasattr (node ,'outputs'):
            outputs =[f"{out.name}"for out in node .outputs ]
            if outputs :
                node_info +=f" | Outputs: {', '.join(outputs)}"
        nodes_info .append (node_info )

    links_info =[]
    for link in tree .links :
        links_info .append (f"{link.from_node.name}.{link.from_socket.name} → {link.to_node.name}.{link.to_socket.name}")

    result =f"Shader Tree: {shader_tree_id} (Material: {material.name})\n\nNodes:\n"
    result +="\n".join (nodes_info )if nodes_info else "No nodes"
    result +="\n\nConnections:\n"
    result +="\n".join (links_info )if links_info else "No connections"

    return {"status":"success","result":result }


def list_shader_trees_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    object_name =arguments ['object']

    obj =bpy .data .objects .get (object_name )
    if not obj :
        return {"status":"error","result":f"Object '{object_name}' not found"}

    if not hasattr (obj .data ,'materials'):
        return {"status":"error","result":f"Object '{object_name}' cannot have materials"}

    materials =[]
    for i ,mat_slot in enumerate (obj .material_slots ):
        if mat_slot .material :
            mat =mat_slot .material 
            tree_id =None 
            for tid ,stored_mat in _shader_trees .items ():
                if stored_mat ==mat :
                    tree_id =tid 
                    break 
            materials .append (f"Slot {i}: {mat.name}"+(f" (tree_id: {tree_id})"if tree_id else ""))

    result =f"Materials on '{object_name}':\n"+"\n".join (materials )if materials else f"No materials on '{object_name}'"
    return {"status":"success","result":result }


def init_shader_tree_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    global _next_tree_id 
    object_name =arguments ['object']
    material_name =arguments .get ('material')

    obj =bpy .data .objects .get (object_name )
    if not obj :
        return {"status":"error","result":f"Object '{object_name}' not found"}

    if not hasattr (obj .data ,'materials'):
        return {"status":"error","result":f"Object '{object_name}' cannot have materials"}

    if material_name :
        material =bpy .data .materials .get (material_name )
        if not material :
            material =bpy .data .materials .new (name =material_name )
    else :
        material_name =f"Material_{_next_tree_id}"
        material =bpy .data .materials .new (name =material_name )

    material .use_nodes =True 

    if obj .data .materials :
        obj .data .materials [0 ]=material 
    else :
        obj .data .materials .append (material )

    tree_id =f"shader_{_next_tree_id}"
    _shader_trees [tree_id ]=material 
    _next_tree_id +=1 

    return {"status":"success","result":f"Initialized shader tree {tree_id} for material '{material.name}' (shader_tree_id: {tree_id})"}


def connect_shader_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    shader_tree_id =arguments ['shader_tree_id']
    from_node_id =arguments ['from_node']
    to_node_id =arguments ['to_node']
    from_socket_name =arguments .get ('from_socket')
    to_socket_name =arguments .get ('to_socket')

    if shader_tree_id not in _shader_trees :
        return {"status":"error","result":f"Shader tree {shader_tree_id} not found"}

    material =_shader_trees [shader_tree_id ]
    tree =material .node_tree 

    from_node =tree .nodes .get (from_node_id )
    to_node =tree .nodes .get (to_node_id )

    if not from_node :
        return {"status":"error","result":f"Node '{from_node_id}' not found"}
    if not to_node :
        return {"status":"error","result":f"Node '{to_node_id}' not found"}

    from_socket =None 
    to_socket =None 

    if from_socket_name :
        from_socket =from_node .outputs .get (from_socket_name )
    else :
        for output in from_node .outputs :
            if not output .hide and output .enabled :
                from_socket =output 
                break 

    if to_socket_name :
        to_socket =to_node .inputs .get (to_socket_name )
    else :
        for input_socket in to_node .inputs :
            if not input_socket .is_linked and not input_socket .hide and input_socket .enabled :
                if from_socket and from_socket .type ==input_socket .type :
                    to_socket =input_socket 
                    break 
        if not to_socket :
            for input_socket in to_node .inputs :
                if not input_socket .is_linked and not input_socket .hide and input_socket .enabled :
                    to_socket =input_socket 
                    break 

    if not from_socket :
        return {"status":"error","result":f"Could not find suitable output socket on '{from_node_id}'"}
    if not to_socket :
        return {"status":"error","result":f"Could not find suitable input socket on '{to_node_id}'"}

    tree .links .new (from_socket ,to_socket )

    return {"status":"success","result":f"Connected {from_node_id}.{from_socket.name} → {to_node_id}.{to_socket.name}"}


def disconnect_shader_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    shader_tree_id =arguments ['shader_tree_id']
    node_id =arguments ['node']
    socket_name =arguments ['socket']

    if shader_tree_id not in _shader_trees :
        return {"status":"error","result":f"Shader tree {shader_tree_id} not found"}

    material =_shader_trees [shader_tree_id ]
    tree =material .node_tree 

    node =tree .nodes .get (node_id )
    if not node :
        return {"status":"error","result":f"Node '{node_id}' not found"}

    socket =node .inputs .get (socket_name )
    if not socket :
        socket =node .outputs .get (socket_name )

    if not socket :
        return {"status":"error","result":f"Socket '{socket_name}' not found on node '{node_id}'"}

    links_to_remove =[link for link in tree .links if link .from_socket ==socket or link .to_socket ==socket ]
    for link in links_to_remove :
        tree .links .remove (link )

    return {"status":"success","result":f"Disconnected socket '{socket_name}' on node '{node_id}'"}


def remove_shader_node_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    shader_tree_id =arguments ['shader_tree_id']
    node_id =arguments ['node_id']

    if shader_tree_id not in _shader_trees :
        return {"status":"error","result":f"Shader tree {shader_tree_id} not found"}

    material =_shader_trees [shader_tree_id ]
    tree =material .node_tree 

    node =tree .nodes .get (node_id )
    if not node :
        return {"status":"error","result":f"Node '{node_id}' not found"}

    tree .nodes .remove (node )

    return {"status":"success","result":f"Removed node '{node_id}'"}


def set_shader_param_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    shader_tree_id =arguments ['shader_tree_id']
    node_id =arguments ['node_id']
    param =arguments ['param']
    value =arguments ['value']

    if shader_tree_id not in _shader_trees :
        return {"status":"error","result":f"Shader tree {shader_tree_id} not found"}

    material =_shader_trees [shader_tree_id ]
    tree =material .node_tree 

    node =tree .nodes .get (node_id )
    if not node :
        return {"status":"error","result":f"Node '{node_id}' not found"}

    if hasattr (node ,param ):
        setattr (node ,param ,value )
        return {"status":"success","result":f"Set {param}={value} on node '{node_id}'"}

    if param in node .inputs :
        socket =node .inputs [param ]
        if hasattr (socket ,'default_value'):
            socket .default_value =value 
            return {"status":"success","result":f"Set input '{param}'={value} on node '{node_id}'"}

    return {"status":"error","result":f"Parameter '{param}' not found on node '{node_id}'"}

