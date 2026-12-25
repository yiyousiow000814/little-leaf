"""Create the cooked vertex palette material from inside Unreal Editor."""
import unreal as ue
asset_path='/Game/Leaf/M_Cafe'
if not ue.EditorAssetLibrary.does_asset_exist(asset_path):
    mat=ue.AssetToolsHelpers.get_asset_tools().create_asset('M_Cafe','/Game/Leaf',ue.Material,ue.MaterialFactoryNew())
    edit=ue.MaterialEditingLibrary
    paint=edit.create_material_expression(mat,ue.MaterialExpressionVertexColor,-450,0)
    assert edit.connect_material_property(paint,'',ue.MaterialProperty.MP_BASE_COLOR)
    ambient=edit.create_material_expression(mat,ue.MaterialExpressionMultiply,-210,180)
    ambient.set_editor_property('const_b',.78)
    assert edit.connect_material_expressions(paint,'',ambient,'A')
    assert edit.connect_material_property(ambient,'',ue.MaterialProperty.MP_EMISSIVE_COLOR)
    gloss=edit.create_material_expression(mat,ue.MaterialExpressionConstant,-250,310)
    gloss.set_editor_property('r',.79)
    assert edit.connect_material_property(gloss,'',ue.MaterialProperty.MP_ROUGHNESS)
    # Compile only the saved graph when loaded by the game.
    assert ue.EditorAssetLibrary.save_loaded_asset(mat)
# Keep the enamel highlight on the lit side of the screen as the player orbits.
if not ue.EditorAssetLibrary.does_asset_exist('/Game/Leaf/M_Daybook'):
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import DaybookLight as light
    mat=ue.AssetToolsHelpers.get_asset_tools().create_asset('M_Daybook','/Game/Leaf',ue.Material,ue.MaterialFactoryNew())
    mat.set_editor_property('shading_model',ue.MaterialShadingModel.MSM_UNLIT)
    edit=ue.MaterialEditingLibrary
    def node(kind,**properties):
        n=edit.create_material_expression(mat,getattr(ue,'MaterialExpression'+kind))
        for key,val in properties.items():n.set_editor_property(key,val)
        return n
    def link(value,dest,pin):
        if isinstance(value,float):value=node('Constant',r=value)
        assert edit.connect_material_expressions(value,'',dest,pin)
    def op(kind):
        def make(a,b):
            expr=node(kind)
            link(a,expr,'A')
            link(b,expr,'B')
            return expr
        return make
    def power(a,b):
        expr=node('Power',const_exponent=b)
        link(a,expr,'Base')
        return expr
    def dot(a,axis):
        # The C++ camera sends its world axes. The artist light stays in view space.
        v=None
        for component,param in zip(axis,('LeafRight','LeafUp','LeafForward')):
            term=op('Multiply')(basis[param],component)
            v=term if v is None else op('Add')(v,term)
        return op('DotProduct')(a,v)
    basis={key:node('VectorParameter',parameter_name=key) for key in ('LeafRight','LeafUp','LeafForward')}
    col=node('VertexColor')
    warmth=op('DotProduct')(col,node('Constant3Vector',constant=ue.LinearColor(1,0,-1,0)))
    result=light.shade(node('PixelNormalWS'),col,dot,op('Multiply'),op('Add'),power,
                       lambda x:op('Max')(0.,x),warmth)
    assert edit.connect_material_property(result,'',ue.MaterialProperty.MP_EMISSIVE_COLOR)
    edit.layout_material_expressions(mat)
    # Compile only the saved graph when loaded by the game.
    assert ue.EditorAssetLibrary.save_loaded_asset(mat)
# Import original HUD artwork once, without baking status or amounts into the images.
from pathlib import Path
for name in ('rail','wallet','sign'):
    asset='/Game/Leaf/'+name
    if ue.EditorAssetLibrary.does_asset_exist(asset):continue
    task=ue.AssetImportTask()
    task.filename=str(Path(__file__).resolve().parents[1]/'Art/Original/Hud'/(name+'.png'))
    task.destination_path='/Game/Leaf'
    task.automated=True
    task.save=True
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture=ue.EditorAssetLibrary.load_asset(asset)
    assert texture,asset
    texture.set_editor_property('compression_settings',ue.TextureCompressionSettings.TC_EDITOR_ICON)
    texture.set_editor_property('lod_group',ue.TextureGroup.TEXTUREGROUP_UI)
    texture.set_editor_property('srgb',True)
    assert ue.EditorAssetLibrary.save_loaded_asset(texture)
ue.log('LEAF_MATERIAL_READY')

# The exported sheets use straight alpha. Tint and opacity come from the original
# effect tracks, with depth tested in the world against the cafe and cast.
for name in ['FxCup','FxSteam','FxExchange','FxStoveB','FxPour','FxWater']+['FxEntry%d'%i for i in range(4)]:
    path='/Game/Leaf/'+name
    if not ue.EditorAssetLibrary.does_asset_exist(path):
        task=ue.AssetImportTask()
        task.filename=str(Path(__file__).resolve().parents[1]/'Art/Original/FX'/(name+'.png'))
        task.destination_path='/Game/Leaf'
        task.automated=True
        ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        texture=ue.EditorAssetLibrary.load_asset(path)
        assert texture,name
        texture.set_editor_property('compression_settings',ue.TextureCompressionSettings.TC_EDITOR_ICON)
        texture.set_editor_property('srgb',True)
        texture.set_editor_property('never_stream',True)
        texture.set_editor_property('mip_gen_settings',ue.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        assert ue.EditorAssetLibrary.save_loaded_asset(texture)
if not ue.EditorAssetLibrary.does_asset_exist('/Game/Leaf/M_LeafFX'):
    mat=ue.AssetToolsHelpers.get_asset_tools().create_asset('M_LeafFX','/Game/Leaf',ue.Material,ue.MaterialFactoryNew())
    mat.set_editor_property('shading_model',ue.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('blend_mode',ue.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('two_sided',True)
    edit=ue.MaterialEditingLibrary
    tex=edit.create_material_expression(mat,ue.MaterialExpressionTextureSampleParameter2D,-480,0)
    tex.set_editor_property('texture',ue.EditorAssetLibrary.load_asset('/Engine/EngineResources/WhiteSquareTexture'))
    tex.set_editor_property('parameter_name','Sheet')
    vertex=edit.create_material_expression(mat,ue.MaterialExpressionVertexColor,-480,330)
    for component,prop in [('',ue.MaterialProperty.MP_EMISSIVE_COLOR),('A',ue.MaterialProperty.MP_OPACITY)]:
        product=edit.create_material_expression(mat,ue.MaterialExpressionMultiply,-200,0 if not component else 260)
        assert edit.connect_material_expressions(tex,component,product,'A')
        assert edit.connect_material_expressions(vertex,component,product,'B')
        assert edit.connect_material_property(product,'',prop)
    assert ue.EditorAssetLibrary.save_loaded_asset(mat)
ue.log('LEAF_FX_READY')
