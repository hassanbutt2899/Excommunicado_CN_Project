import {defineConfig} from 'vite';
import vue from '@vitejs/plugin-vue';
const target=process.env.API_PROXY_TARGET || 'http://127.0.0.1:8000';
export default defineConfig({plugins:[vue()],server:{host:'127.0.0.1',port:5173,strictPort:true,watch:{usePolling:process.cwd().startsWith('/mnt/'),interval:500},proxy:{'/api':{target,changeOrigin:false,configure(proxy){proxy.on('error',(err,req,res)=>{if(!res.headersSent){res.writeHead(502,{'Content-Type':'application/json'});res.end(JSON.stringify({success:false,error:'FastAPI proxy unavailable. Start backend on port 8000.'}));}})}}}}});
