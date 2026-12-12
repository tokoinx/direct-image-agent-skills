// Modified from Direct v0.1. Prompts travel via stdin.
import {fileURLToPath} from 'node:url';
import {spawn} from 'node:child_process';
export async function googleGenerate(prompt,out,refs=[],opts={}) {
  if(opts.model && opts.model !== 'gemini-nano-banana-3') throw Error('Unsupported model');
  const args=[fileURLToPath(new URL('./google_nb3.py',import.meta.url)), '--out',out,
    '--ratio',opts.ratio||opts.aspectRatio||'3:4','--size',opts.quality||opts.imageSize||'2K',
    '--background',opts.background||'auto','--thinking',opts.thinking||opts.thinkingLevel||'medium'];
  if(opts.ledger) args.push('--ledger',opts.ledger);
  for(const ref of refs) args.push('--ref',ref);
  await new Promise((resolve,reject)=>{
    const child=spawn('python3',args,{stdio:['pipe','ignore','inherit'],timeout:380000});
    const fail=()=>reject(Error('Generation stopped. Inspect attempt ledger before retry.'));
    child.once('error',fail);
    child.stdin.on('error',fail);
    child.once('close',code=>code===0?resolve():fail());
    child.stdin.end(prompt);
  });
  return out;
}
