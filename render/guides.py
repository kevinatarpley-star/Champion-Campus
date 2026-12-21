"""Preserve write_still output while exporting Cycles' raw OIDN feature passes."""
import os

_slots = {}

def set_name(name):
    if not _slots:
        raise RuntimeError("Call guides.setup first")
    if not name or os.path.basename(name) != name:
        raise ValueError("Pass a shot name without a path or extension")
    for key, slot in _slots.items():
        slot.path = name + '_' + key + '_####'

def setup(s, base):
    if s.render.engine != 'CYCLES':
        raise ValueError('Use Cycles for denoising feature passes')
    layer = s.view_layers[0]
    s.cycles.use_denoising = False
    layer.cycles.denoising_store_passes = True
    layer.update_render_passes()
    s.use_nodes = True
    s.render.use_compositing = True
    tree = s.node_tree
    nodes = tree.nodes
    layers = next((n for n in nodes if n.type == 'R_LAYERS' and n.layer == layer.name), None)
    if layers is None:
        layers = nodes.new('CompositorNodeRLayers')
        layers.layer = layer.name
    composite = next((n for n in nodes if n.type == 'COMPOSITE'), None)
    if composite is None:
        composite = nodes.new('CompositorNodeComposite')
    if not composite.inputs['Image'].is_linked:
        tree.links.new(layers.outputs['Image'], composite.inputs['Image'])
    out = nodes.new('CompositorNodeOutputFile')
    out.base_path = os.path.join(os.path.abspath(base), 'render', 'aux')
    os.makedirs(out.base_path, exist_ok=True)
    out.format.file_format = 'OPEN_EXR'
    out.format.color_mode = 'RGB'
    out.format.color_depth = '16'
    out.format.exr_codec = 'ZIP'
    _slots.clear()
    for key, socket in [('albedo','Denoising Albedo'), ('normal','Denoising Normal')]:
        if socket not in layers.outputs:
            raise RuntimeError('Unavailable Cycles pass ' + socket)
        if _slots:
            out.file_slots.new(key)
        _slots[key] = out.file_slots[-1]
        tree.links.new(layers.outputs[socket], out.inputs[-1])
    set_name('shot')
    return set_name
