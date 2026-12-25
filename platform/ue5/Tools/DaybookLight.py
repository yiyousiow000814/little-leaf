"""Daybook enamel and brass. Directions are camera right, up, forward."""
KEY=(-.54,.68,-.46)
GLINT=(-.458,.337,-.823)
def shade(normal, colour, dot, scale, add, power, positive, warmth):
    diffuse=add(.535,scale(.543,positive(dot(normal,KEY))))
    polish=add(.038,scale(.965,power(positive(warmth),2.0)))
    alignment=positive(dot(normal,GLINT))
    # A broad softbox reflection with a fine bright rim on polished brass.
    crossed=add(alignment,-.937)
    ring=positive(add(1.,scale(-800.,scale(crossed,crossed))))
    spot=scale(polish,add(power(alignment,16.),scale(.43,power(ring,2.))))
    return add(scale(colour,diffuse),spot)

def preview(exposure):
    import bpy
    m=bpy.data.materials.new('Daybook • glazed porcelain')
    m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    def node(kind,*args,output=0,op=None):
        n=t.nodes.new('ShaderNode'+kind)
        if op:n.operation=op
        for i,v in enumerate(args):
            if isinstance(v,bpy.types.NodeSocket):t.links.new(v,n.inputs[i])
            else:n.inputs[i].default_value=v
        return n.outputs[output]
    n=t.nodes.new('ShaderNodeVectorTransform')
    n.vector_type='NORMAL'
    n.convert_from='WORLD'
    n.convert_to='CAMERA'
    t.links.new(node('NewGeometry',output='Normal'),n.inputs[0])
    colour=t.nodes.new('ShaderNodeVertexColor')
    colour.layer_name='Palette'
    col=colour.outputs[0]
    def dot(a,b):return node('VectorMath',a,b,op='DOT_PRODUCT',output='Value')
    def mul(a,b):return node('Math',a,b,op='MULTIPLY')
    def scale(a,b):
        if a==col:return node('VectorMath',a,(0,0,0),(0,0,0),b,op='SCALE')
        return mul(a,b)
    def add(a,b):
        if getattr(a,'type','')=='VECTOR':return node('VectorMath',a,b,op='ADD')
        return node('Math',a,b,op='ADD')
    rgb=shade(n.outputs[0],col,dot,scale,add,lambda a,b:node('Math',a,b,op='POWER'),
              lambda a:node('Math',a,0.,op='MAXIMUM'),dot(col,(1,0,-1)))
    result=node('Emission',rgb,2**(-exposure))
    t.links.new(result,t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    if hasattr(m,'cycles'):m.cycles.emission_sampling='NONE'
    return m
