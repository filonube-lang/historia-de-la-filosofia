// Formato común de los materiales. Nunca se interpreta HTML del contenido.
function styled(node, value, plain = (target, text) => target.append(text)) {
  const pattern = /\*\*([^*\n]+)\*\*|\*([^*\n]+)\*/g;
  let start = 0;
  for (const match of value.matchAll(pattern)) {
    if (match.index > start) plain(node, value.slice(start, match.index));
    const mark = document.createElement(match[1] ? 'strong' : 'em');
    if (match[1]) plain(mark, match[1]);
    else mark.textContent = match[2];
    node.append(mark);
    start = match.index + match[0].length;
  }
  if (start < value.length) plain(node, value.slice(start));
  return node;
}
function unstyled(value) {
  return value.replace(/\*\*([^*\n]+)\*\*|\*([^*\n]+)\*/g, '$1$2');
}
