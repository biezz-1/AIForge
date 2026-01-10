import bpy 
from typing import Dict ,Any 

_compositor_trees ={}
_next_tree_id =1 

def init_compositor_tree_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    global _next_tree_id 

    scene =context .scene 
    scene .use_nodes =True 
    tree =scene .node_tree 

    tree_id =f"compositor_{_next_tree_id}"
    _compositor_trees [tree_id ]=scene 
    _next_tree_id +=1 

    return {"status":"success","result":f"Initialized compositor tree {tree_id} (compositor_tree_id: {tree_id})"}

def inspect_compositor_tree_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    compositor_tree_id =arguments ['compositor_tree_id']

    if compositor_tree_id not in _compositor_trees :
        return {"status":"error","result":f"Compositor tree {compositor_tree_id} not found"}

    scene =_compositor_trees [compositor_tree_id ]
    if not scene or not scene .node_tree :
        return {"status":"error","result":f"Scene or node tree no longer exists"}

    tree =scene .node_tree 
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

    result =f"Compositor Tree: {compositor_tree_id}\n\nNodes:\n"
    result +="\n".join (nodes_info )if nodes_info else "No nodes"
    result +="\n\nConnections:\n"
    result +="\n".join (links_info )if links_info else "No connections"

    return {"status":"success","result":result }

def connect_compositor_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    compositor_tree_id =arguments ['compositor_tree_id']
    from_node_id =arguments ['from_node']
    to_node_id =arguments ['to_node']
    from_socket_name =arguments .get ('from_socket')
    to_socket_name =arguments .get ('to_socket')

    if compositor_tree_id not in _compositor_trees :
        return {"status":"error","result":f"Compositor tree {compositor_tree_id} not found"}

    scene =_compositor_trees [compositor_tree_id ]
    tree =scene .node_tree 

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

def disconnect_compositor_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    compositor_tree_id =arguments ['compositor_tree_id']
    node_id =arguments ['node']
    socket_name =arguments ['socket']

    if compositor_tree_id not in _compositor_trees :
        return {"status":"error","result":f"Compositor tree {compositor_tree_id} not found"}

    scene =_compositor_trees [compositor_tree_id ]
    tree =scene .node_tree 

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

def remove_compositor_node_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    compositor_tree_id =arguments ['compositor_tree_id']
    node_id =arguments ['node_id']

    if compositor_tree_id not in _compositor_trees :
        return {"status":"error","result":f"Compositor tree {compositor_tree_id} not found"}

    scene =_compositor_trees [compositor_tree_id ]
    tree =scene .node_tree 

    node =tree .nodes .get (node_id )
    if not node :
        return {"status":"error","result":f"Node '{node_id}' not found"}

    tree .nodes .remove (node )

    return {"status":"success","result":f"Removed node '{node_id}'"}

def set_compositor_param_tool (arguments :Dict [str ,Any ],context )->Dict [str ,Any ]:
    compositor_tree_id =arguments ['compositor_tree_id']
    node_id =arguments ['node_id']
    param =arguments ['param']
    value =arguments ['value']

    if compositor_tree_id not in _compositor_trees :
        return {"status":"error","result":f"Compositor tree {compositor_tree_id} not found"}

    scene =_compositor_trees [compositor_tree_id ]
    tree =scene .node_tree 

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

