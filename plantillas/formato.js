// Se admite _cursiva_ dentro de **negrita** y a la inversa.
const inlineFormat = /\*\*([^*\n]+)\*\*|\*([^*\n]+)\*|(?<![\p{L}\p{N}])_([^_\n]+)_(?![\p{L}\p{N}])/gu;
function styled(node, value, plain = (target, text) => target.append(text)) {
  let start = 0;
  for (const match of value.matchAll(inlineFormat)) {
    if (match.index > start) plain(node, value.slice(start, match.index));
    const mark = document.createElement(match[1] ? 'strong' : 'em');
    if (match[1]) styled(mark, match[1], plain);
    else styled(mark, match[2] || match[3]);
    node.append(mark);
    start = match.index + match[0].length;
  }
  if (start < value.length) plain(node, value.slice(start));
  return node;
}
function unstyled(value) {
  return value.replace(inlineFormat, (_, bold, italic, nested) => unstyled(bold || italic || nested));
}
