import {readFileSync} from 'node:fs';
export function withNotices(document) {
  const fragment = readFileSync(new URL('./licenses.fragment',import.meta.url),'utf8');
  if (!fragment.startsWith('<aside id="direct-licenses"')) throw Error('Missing attribution page');
  const end = /<\/body>\s*<\/html>\s*$/i.exec(document) || /<\/html>\s*$/i.exec(document);
  if (!end) throw Error('Missing HTML end tag');
  return document.slice(0,end.index) + fragment + document.slice(end.index);
}
