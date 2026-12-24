// Each WebP holds premultiplied colour above coverage. Let the browser decode
// outside the game's frame loop. The two clipped halves implement bg*(1-a)+rgb.
(() => {
  if (!CSS.supports('mix-blend-mode', 'plus-lighter')) return;
  const layer = style => {
    const node = document.createElement('div');
    node.style.cssText = 'position:fixed;pointer-events:none;overflow:hidden;z-index:8;' + style;
    node.setAttribute('aria-hidden', 'true');
    document.body.append(node);
    return node;
  };
  const veil = layer('inset:0;opacity:0;backdrop-filter:blur(5px);background:radial-gradient(circle at 50% 45%,#183e39bf,#113335ce 52%,#061926e6)');
  const size = 'left:50%;top:50%;transform:translate(-50%,-50%);width:min(124.444vw,127.273vh);aspect-ratio:14/11;';
  const mask = layer(size + 'mix-blend-mode:multiply');
  const light = layer(size + 'mix-blend-mode:plus-lighter');
  let generation = 0, displayed = 0, failed = false;
  window.LittleLeafSaving = {
    present(data, fade) {
      veil.style.opacity = fade;
      const ticket = ++generation;
      const image = new Image();
      image.style.cssText = 'display:block;width:100%;height:200%';
      image.src = 'data:image/webp;base64,' + data;
      image.decode().then(() => {
        if (ticket <= displayed) return;
        displayed = ticket;
        const alpha = image.cloneNode();
        alpha.style.transform = 'translateY(-50%)';
        alpha.style.filter = 'invert(1)';
        mask.replaceChildren(alpha);
        light.replaceChildren(image);
      }).catch(() => { failed = true; });
      return !failed;
    },
    close() {
      displayed = Infinity;
      veil.remove();
      mask.remove();
      light.remove();
      delete window.LittleLeafSaving;
    }
  };
})();
