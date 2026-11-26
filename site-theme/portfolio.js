// Reveal a linked troubleshooting case if its content is inside a closed details element.
function revealHash() {
  if (!location.hash) return;
  let id;
  try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
  const target = document.getElementById(id) || document.getElementsByName(id)[0];
  if (!target) return;
  let node = target;
  while (node) {
    if (node.tagName === 'DETAILS') node.open = true;
    node = node.parentElement;
  }
  // Some case anchors are placed just before the details block.
  if (target.nextElementSibling?.tagName === 'DETAILS') target.nextElementSibling.open = true;
  requestAnimationFrame(() => target.scrollIntoView({block:'start'}));
}
window.addEventListener('hashchange', revealHash);
revealHash();

// Render Mermaid diagrams without changing the original Markdown.
// Closed details are rendered when opened. On failure, keep the source visible.
const blocks = [...document.querySelectorAll('pre > code.language-mermaid')];
if (blocks.length) {
  try {
    const {default: mermaid} = await import('https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs');
    mermaid.initialize({startOnLoad:false, securityLevel:'strict', theme:'base', themeVariables:{primaryColor:'#f2ece6',primaryTextColor:'#102536',primaryBorderColor:'#9d806f',lineColor:'#7b8790',secondaryColor:'#e8eff3',tertiaryColor:'#faf8f5',fontFamily:'Segoe UI, Malgun Gothic, sans-serif'}});
    let index = 0;
    let queue = Promise.resolve();
    function visible(block) { return !block.closest('details:not([open])'); }
    function schedule() {
      queue = queue.then(async () => {
        for (const block of blocks) {
          if (!block.isConnected || block.dataset.attempted || !visible(block)) continue;
          block.dataset.attempted = 'true';
          try {
            const {svg, bindFunctions} = await mermaid.render(`portfolio-diagram-${++index}`, block.textContent);
            const wrapper = document.createElement('div');
            wrapper.className = 'mermaid-diagram'; wrapper.innerHTML = svg;
            block.parentElement.replaceWith(wrapper); bindFunctions?.(wrapper);
          } catch (error) { console.warn('Mermaid source retained:', error); }
        }
      });
    }
    document.querySelectorAll('details').forEach(d=>d.addEventListener('toggle', schedule));
    schedule();
  } catch (error) { console.warn('Mermaid module unavailable; source retained.',error); }
}
