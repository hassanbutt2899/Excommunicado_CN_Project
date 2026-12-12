export async function api(path, method='GET', body) {
  const controller=new AbortController(); const timer=setTimeout(()=>controller.abort(),15000);
  try {
    const r=await fetch('/api/v1'+path,{method,credentials:'same-origin',cache:'no-store',signal:controller.signal,headers:{Accept:'application/json',...(body?{'Content-Type':'application/json'}:{})},body:body?JSON.stringify(body):undefined});
    const raw=await r.text(); let j;
    try {j=JSON.parse(raw)} catch {throw Object.assign(new Error(`API returned a non-JSON response (${r.status}). Check that FastAPI is running on port 8000 and Vite/Nginx is forwarding /api.`),{status:r.status});}
    if(!r.ok||j?.success===false) throw Object.assign(new Error(typeof j?.error==='string'?j.error:typeof j?.detail==='string'?j.detail:`API request failed (HTTP ${r.status})`),{status:r.status});
    return j && Object.hasOwn(j,'data')?j.data:j;
  } catch(e) {if(e.name==='AbortError') throw new Error('API request timed out. Check backend and PostgreSQL. For transactions, check history before retrying.'); if(e instanceof TypeError) throw new Error('Cannot reach API. Check FastAPI, Vite proxy and network connection.'); throw e;} finally {clearTimeout(timer)}
}
